"""
Modelo para la entidad Employee
"""
import os
from datetime import datetime
from models.base_model import BaseModel
from utils.exceptions import EntityNotFoundError, EntityInUseError
from utils.validators import Validator


class Employee(BaseModel):
    """Modelo para gestionar empleados"""

    def __init__(self, db_connection):
        super().__init__(db_connection)
        self.table_name = "Employees"
        self.entity_name = "Empleado"
        self.field_mapping = [
            'EmployeeID', 'LastName', 'FirstName',
            'BirthDate', 'Photo', 'Notes'
        ]
        # Configuración para imágenes
        self.image_base_path = os.path.join('assets', 'images', 'employees')
        self.temp_image_path = os.path.join('assets', 'images', 'temp')
        self.default_image = os.path.join(self.image_base_path, 'default.png')
        self.allowed_extensions = ['.jpg', '.jpeg', '.png', '.gif']
        self.max_image_size = 5 * 1024 * 1024  # 5MB

    def create(self, last_name, first_name, birth_date=None, photo_path=None, notes=None):
        """
        Crea un nuevo empleado

        Args:
            last_name (str): Apellido (requerido)
            first_name (str): Nombre (requerido)
            birth_date (str): Fecha de nacimiento en formato YYYY-MM-DD (opcional)
            photo_path (str): Ruta temporal de la foto (opcional)
            notes (str): Notas (opcional)

        Returns:
            int: ID del empleado creado
        """
        # Validaciones
        validated_data = self._validate_employee_data(
            last_name, first_name, birth_date, notes
        )

        # Llamar procedimiento almacenado sin la imagen primero
        parameters = (
            validated_data['last_name'],
            validated_data['first_name'],
            validated_data['birth_date'],
            None,  # Photo se actualizará después
            validated_data['notes']
        )

        results = self.call_procedure('sp_InsertEmployee', parameters)

        if results and len(results) > 0:
            employee_id = results[0][0]

            # Procesar imagen si se proporcionó
            if photo_path:
                final_photo_name = self._process_employee_image(employee_id, photo_path)
                if final_photo_name:
                    # Actualizar el registro con el nombre de la foto
                    self._update_photo_field(employee_id, final_photo_name)

            return employee_id

        raise DatabaseOperationError("No se pudo obtener el ID del empleado creado")

    def get_by_id(self, employee_id):
        """
        Obtiene un empleado por su ID

        Args:
            employee_id (int): ID del empleado

        Returns:
            dict: Datos del empleado con ruta completa de imagen
        """
        validated_id = Validator.validate_integer(
            str(employee_id), "ID del Empleado", allow_empty=False, min_value=1
        )

        results = self.call_procedure('sp_GetEmployee', (validated_id,))

        if not results:
            raise EntityNotFoundError(self.entity_name, employee_id)

        employee_data = self._format_entity_data(results[0], self.field_mapping)

        # Añadir ruta completa de la imagen
        employee_data['image_path'] = self._get_employee_image_path(
            employee_id, employee_data.get('Photo')
        )

        return employee_data

    def update(self, employee_id, last_name, first_name, birth_date=None,
               photo_path=None, notes=None, update_image=False):
        """
        Actualiza un empleado existente

        Args:
            employee_id (int): ID del empleado
            last_name (str): Apellido
            first_name (str): Nombre
            birth_date (str): Fecha de nacimiento
            photo_path (str): Nueva ruta de imagen (opcional)
            notes (str): Notas
            update_image (bool): Si se debe actualizar la imagen

        Returns:
            bool: True si se actualizó correctamente
        """
        # Validar ID
        validated_id = Validator.validate_integer(
            str(employee_id), "ID del Empleado", allow_empty=False, min_value=1
        )

        # Validar datos
        validated_data = self._validate_employee_data(
            last_name, first_name, birth_date, notes
        )

        # Obtener datos actuales para preservar la imagen si no se actualiza
        current_data = self.get_by_id(employee_id)
        current_photo = current_data.get('Photo')

        # Procesar nueva imagen si se proporcionó
        photo_name = current_photo
        if update_image and photo_path:
            # Eliminar imagen anterior si existe
            if current_photo:
                self._delete_employee_image(employee_id, current_photo)

            # Procesar nueva imagen
            photo_name = self._process_employee_image(employee_id, photo_path)

        # Llamar procedimiento almacenado
        parameters = (
            validated_id,
            validated_data['last_name'],
            validated_data['first_name'],
            validated_data['birth_date'],
            photo_name,
            validated_data['notes']
        )

        self.call_procedure('sp_UpdateEmployee', parameters)
        return True

    def delete(self, employee_id):
        """
        Elimina un empleado

        Args:
            employee_id (int): ID del empleado

        Returns:
            bool: True si se eliminó correctamente
        """
        validated_id = Validator.validate_integer(
            str(employee_id), "ID del Empleado", allow_empty=False, min_value=1
        )

        # Obtener datos del empleado antes de eliminar para limpiar imagen
        try:
            employee_data = self.get_by_id(employee_id)
            photo_name = employee_data.get('Photo')
        except EntityNotFoundError:
            photo_name = None

        try:
            self.call_procedure('sp_DeleteEmployee', (validated_id,))

            # Eliminar imagen asociada si existe
            if photo_name:
                self._delete_employee_image(employee_id, photo_name)

            return True
        except Exception as e:
            error_msg = str(e).lower()
            if "tiene órdenes asociadas" in error_msg or "orders" in error_msg:
                raise EntityInUseError(self.entity_name, employee_id, "órdenes")
            raise

    def get_all(self):
        """
        Obtiene todos los empleados

        Returns:
            list: Lista de diccionarios con datos de empleados
        """
        results = self.call_procedure('sp_GetAllEmployees')
        employees = []

        for row in results:
            employee_data = self._format_entity_data(row, self.field_mapping)
            employee_data['image_path'] = self._get_employee_image_path(
                employee_data['EmployeeID'], employee_data.get('Photo')
            )
            employees.append(employee_data)

        return employees

    def search(self, search_term):
        """
        Busca empleados por nombre o apellido

        Args:
            search_term (str): Término de búsqueda

        Returns:
            list: Lista de empleados que coinciden
        """
        if not search_term or not search_term.strip():
            return []

        results = self.call_procedure('sp_SearchEmployees', (search_term.strip(),))
        employees = []

        for row in results:
            employee_data = self._format_entity_data(row, self.field_mapping)
            employee_data['image_path'] = self._get_employee_image_path(
                employee_data['EmployeeID'], employee_data.get('Photo')
            )
            employees.append(employee_data)

        return employees

    def _validate_employee_data(self, last_name, first_name, birth_date, notes):
        """
        Valida los datos de un empleado

        Args:
            last_name (str): Apellido
            first_name (str): Nombre
            birth_date (str): Fecha de nacimiento
            notes (str): Notas

        Returns:
            dict: Datos validados
        """
        validated_data = {}

        # Validar apellido (requerido)
        validated_data['last_name'] = Validator.validate_string_length(
            last_name, "Apellido", min_length=1, max_length=15, allow_empty=False
        )

        # Validar nombre (requerido)
        validated_data['first_name'] = Validator.validate_string_length(
            first_name, "Nombre", min_length=1, max_length=15, allow_empty=False
        )

        # Validar fecha de nacimiento (opcional)
        validated_data['birth_date'] = Validator.validate_date(
            birth_date if birth_date is not None else "",
            "Fecha de Nacimiento", allow_empty=True
        )

        # Validar notas (opcional)
        validated_data['notes'] = Validator.validate_string_length(
            notes if notes is not None else "",
            "Notas", max_length=1024, allow_empty=True
        )

        return validated_data

    def _process_employee_image(self, employee_id, temp_image_path):
        """
        Procesa y guarda la imagen de un empleado

        Args:
            employee_id (int): ID del empleado
            temp_image_path (str): Ruta temporal de la imagen

        Returns:
            str: Nombre del archivo de imagen final o None si hay error
        """
        try:
            if not os.path.exists(temp_image_path):
                return None

            # Validar tamaño del archivo
            file_size = os.path.getsize(temp_image_path)
            if file_size > self.max_image_size:
                raise ValidationError("Imagen", f"debe ser menor a {self.max_image_size // (1024 * 1024)}MB")

            # Validar extensión
            _, ext = os.path.splitext(temp_image_path)
            if ext.lower() not in self.allowed_extensions:
                raise ValidationError("Imagen", f"debe ser de tipo: {', '.join(self.allowed_extensions)}")

            # Crear directorio si no existe
            os.makedirs(self.image_base_path, exist_ok=True)

            # Generar nombre final del archivo
            final_filename = f"emp_{employee_id}{ext.lower()}"
            final_path = os.path.join(self.image_base_path, final_filename)

            # Copiar archivo a ubicación final
            import shutil
            shutil.copy2(temp_image_path, final_path)

            # Eliminar archivo temporal
            try:
                os.remove(temp_image_path)
            except:
                pass  # No es crítico si no se puede eliminar el temporal

            return final_filename

        except Exception as e:
            print(f"Error procesando imagen del empleado {employee_id}: {e}")
            return None

    def _delete_employee_image(self, employee_id, photo_name):
        """
        Elimina la imagen de un empleado

        Args:
            employee_id (int): ID del empleado
            photo_name (str): Nombre del archivo de imagen
        """
        try:
            if photo_name and photo_name != 'default.png':
                image_path = os.path.join(self.image_base_path, photo_name)
                if os.path.exists(image_path):
                    os.remove(image_path)
        except Exception as e:
            print(f"Error eliminando imagen del empleado {employee_id}: {e}")

    def _get_employee_image_path(self, employee_id, photo_name):
        """
        Obtiene la ruta completa de la imagen de un empleado

        Args:
            employee_id (int): ID del empleado
            photo_name (str): Nombre del archivo de foto

        Returns:
            str: Ruta completa de la imagen
        """
        if photo_name:
            image_path = os.path.join(self.image_base_path, photo_name)
            if os.path.exists(image_path):
                return image_path

        # Retornar imagen por defecto si no existe la específica
        return self.default_image if os.path.exists(self.default_image) else None

    def _update_photo_field(self, employee_id, photo_name):
        """
        Actualiza solo el campo Photo del empleado

        Args:
            employee_id (int): ID del empleado
            photo_name (str): Nombre del archivo de foto
        """
        try:
            query = "UPDATE Employees SET Photo = %s WHERE EmployeeID = %s"
            self.db.execute_query(query, (photo_name, employee_id))
            self.db.commit()
        except Exception as e:
            print(f"Error actualizando campo Photo: {e}")