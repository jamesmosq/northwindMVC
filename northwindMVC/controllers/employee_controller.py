"""
Controlador para la gestión de empleados
"""
import os
from datetime import datetime
from controllers.base_controller import BaseController
from utils.validators import Validator
from utils.helpers import safe_str, DataFormatter, ImageProcessor, FileManager
from utils.exceptions import ImageProcessingError, FileOperationError, DatabaseOperationError, ValidationError


class EmployeeController(BaseController):
    """Controlador específico para empleados"""

    def __init__(self, employee_model):
        super().__init__(employee_model)
        self.required_fields = ['last_name', 'first_name']
        self.string_fields = ['last_name', 'first_name', 'notes']

        # Configuración para imágenes
        self.temp_image_dir = os.path.join('assets', 'images', 'temp')
        FileManager.ensure_directory_exists(self.temp_image_dir)

    def create(self, last_name=None, first_name=None, birth_date=None,
               photo_path=None, notes=None):
        """
        Crea un nuevo empleado

        Args:
            last_name (str): Apellido
            first_name (str): Nombre
            birth_date (str): Fecha de nacimiento (YYYY-MM-DD)
            photo_path (str): Ruta de la imagen (opcional)
            notes (str): Notas

        Returns:
            int: ID del empleado creado
        """
        data = {
            'last_name': last_name,
            'first_name': first_name,
            'birth_date': birth_date,
            'photo_path': photo_path,
            'notes': notes
        }
        return super().create(**data)

    def update(self, employee_id, last_name=None, first_name=None,
               birth_date=None, photo_path=None, notes=None, update_image=False):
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
        data = {
            'last_name': last_name,
            'first_name': first_name,
            'birth_date': birth_date,
            'photo_path': photo_path,
            'notes': notes,
            'update_image': update_image
        }
        return super().update(employee_id, **data)

    def _preprocess_create_data(self, **kwargs):
        """Pre-procesa los datos antes de crear un empleado"""
        return self._validate_and_clean_employee_data(**kwargs)

    def _preprocess_update_data(self, entity_id, **kwargs):
        """Pre-procesa los datos antes de actualizar un empleado"""
        return self._validate_and_clean_employee_data(**kwargs)

    def _validate_and_clean_employee_data(self, **kwargs):
        """
        Valida y limpia los datos del empleado

        Returns:
            dict: Datos validados y limpiados
        """
        cleaned_data = {}

        # Validar apellido (requerido)
        last_name = kwargs.get('last_name', '')
        if isinstance(last_name, str):
            last_name = last_name.strip()

        cleaned_data['last_name'] = Validator.validate_string_length(
            safe_str(last_name), "Apellido",
            min_length=1, max_length=15, allow_empty=False
        )
        cleaned_data['last_name'] = DataFormatter.capitalize_name(cleaned_data['last_name'])

        # Validar nombre (requerido)
        first_name = kwargs.get('first_name', '')
        if isinstance(first_name, str):
            first_name = first_name.strip()

        cleaned_data['first_name'] = Validator.validate_string_length(
            safe_str(first_name), "Nombre",
            min_length=1, max_length=15, allow_empty=False
        )
        cleaned_data['first_name'] = DataFormatter.capitalize_name(cleaned_data['first_name'])

        # Validar fecha de nacimiento (opcional)
        birth_date = kwargs.get('birth_date', '')
        if birth_date:
            cleaned_data['birth_date'] = Validator.validate_date(
                safe_str(birth_date), "Fecha de Nacimiento", allow_empty=True
            )

            # Validar que la fecha no sea futura y que la edad sea razonable
            if cleaned_data['birth_date']:
                today = datetime.now()
                if cleaned_data['birth_date'] > today:
                    raise ValidationError("Fecha de Nacimiento", "no puede ser una fecha futura")

                # Calcular edad
                age = today.year - cleaned_data['birth_date'].year
                if today.month < cleaned_data['birth_date'].month or \
                        (today.month == cleaned_data['birth_date'].month and today.day < cleaned_data[
                            'birth_date'].day):
                    age -= 1

                if age < 16:
                    raise ValidationError("Fecha de Nacimiento", "el empleado debe tener al menos 16 años")
                if age > 100:
                    raise ValidationError("Fecha de Nacimiento", "la edad no puede ser mayor a 100 años")
        else:
            cleaned_data['birth_date'] = None

        # Validar notas (opcional)
        notes = kwargs.get('notes', '')
        cleaned_data['notes'] = Validator.validate_string_length(
            safe_str(notes), "Notas", max_length=1024, allow_empty=True
        )

        # Procesar imagen si se proporciona
        photo_path = kwargs.get('photo_path')
        update_image = kwargs.get('update_image', False)

        if photo_path and update_image:
            try:
                # Validar que el archivo de imagen sea válido
                if not ImageProcessor.is_valid_image(photo_path):
                    raise ValidationError("Imagen", "archivo no válido o formato no soportado")

                # Crear una copia temporal procesada
                temp_filename = f"temp_employee_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
                temp_path = os.path.join(self.temp_image_dir, temp_filename)

                # Redimensionar imagen para optimizar almacenamiento
                ImageProcessor.resize_image(photo_path, temp_path, max_width=400, max_height=400)

                cleaned_data['photo_path'] = temp_path
                cleaned_data['update_image'] = True

            except (ImageProcessingError, FileOperationError) as e:
                raise ValidationError("Imagen", str(e))
        else:
            cleaned_data['photo_path'] = None
            cleaned_data['update_image'] = False

        return cleaned_data

    def _postprocess_get_data(self, entity_data):
        """Post-procesa los datos obtenidos de un empleado"""
        if not entity_data:
            return entity_data

        # Asegurar que los campos tengan valores por defecto
        entity_data['LastName'] = entity_data.get('LastName', '')
        entity_data['FirstName'] = entity_data.get('FirstName', '')
        entity_data['Notes'] = entity_data.get('Notes', '')

        # Crear nombre completo
        full_name_parts = []
        if entity_data['FirstName']:
            full_name_parts.append(entity_data['FirstName'])
        if entity_data['LastName']:
            full_name_parts.append(entity_data['LastName'])

        entity_data['FullName'] = ' '.join(full_name_parts)

        # Formatear fecha de nacimiento
        birth_date = entity_data.get('BirthDate')
        if birth_date:
            if isinstance(birth_date, datetime):
                entity_data['FormattedBirthDate'] = birth_date.strftime("%d/%m/%Y")

                # Calcular edad
                today = datetime.now()
                age = today.year - birth_date.year
                if today.month < birth_date.month or \
                        (today.month == birth_date.month and today.day < birth_date.day):
                    age -= 1
                entity_data['Age'] = age
            else:
                entity_data['FormattedBirthDate'] = str(birth_date)
                entity_data['Age'] = None
        else:
            entity_data['FormattedBirthDate'] = ""
            entity_data['Age'] = None

        # Información de imagen
        entity_data['HasImage'] = bool(entity_data.get('image_path'))

        return entity_data

    def save_image_from_file_dialog(self, selected_file_path):
        """
        Procesa una imagen seleccionada desde un diálogo de archivo

        Args:
            selected_file_path (str): Ruta del archivo seleccionado

        Returns:
            str: Ruta del archivo temporal procesado

        Raises:
            ValidationError: Si la imagen no es válida
        """
        try:
            if not selected_file_path or not os.path.exists(selected_file_path):
                raise ValidationError("Imagen", "archivo no encontrado")

            # Validar que sea una imagen
            if not ImageProcessor.is_valid_image(selected_file_path):
                raise ValidationError("Imagen", "formato no válido. Use JPG, PNG, GIF o BMP")

            # Verificar tamaño del archivo (máximo 5MB)
            file_size = FileManager.get_file_size(selected_file_path)
            max_size = 5 * 1024 * 1024  # 5MB
            if file_size > max_size:
                raise ValidationError("Imagen", "el archivo es demasiado grande (máximo 5MB)")

            # Crear archivo temporal procesado
            temp_filename = f"selected_image_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
            temp_path = os.path.join(self.temp_image_dir, temp_filename)

            # Redimensionar y optimizar
            ImageProcessor.resize_image(selected_file_path, temp_path, max_width=400, max_height=400)

            return temp_path

        except (ImageProcessingError, FileOperationError) as e:
            raise ValidationError("Imagen", f"Error procesando imagen: {str(e)}")

    def get_employee_image_data(self, employee_id):
        """
        Obtiene información de la imagen de un empleado

        Args:
            employee_id (int): ID del empleado

        Returns:
            dict: Información de la imagen
        """
        try:
            employee = self.get_by_id(employee_id)

            image_info = {
                'has_image': bool(employee.get('image_path')),
                'image_path': employee.get('image_path'),
                'default_image': self.model.default_image
            }

            if image_info['image_path'] and os.path.exists(image_info['image_path']):
                image_info['file_size'] = FileManager.get_file_size(image_info['image_path'])
                image_info['file_exists'] = True
            else:
                image_info['file_size'] = 0
                image_info['file_exists'] = False
                image_info['image_path'] = image_info['default_image']

            return image_info

        except Exception as e:
            return {
                'has_image': False,
                'image_path': self.model.default_image,
                'file_size': 0,
                'file_exists': False,
                'error': str(e)
            }

    def cleanup_temp_images(self):
        """Limpia imágenes temporales antiguas"""
        try:
            if not os.path.exists(self.temp_image_dir):
                return

            # Eliminar archivos temporales de más de 1 hora
            current_time = datetime.now()
            for filename in os.listdir(self.temp_image_dir):
                file_path = os.path.join(self.temp_image_dir, filename)

                if os.path.isfile(file_path):
                    # Obtener tiempo de modificación del archivo
                    mod_time = datetime.fromtimestamp(os.path.getmtime(file_path))

                    # Si el archivo tiene más de 1 hora, eliminarlo
                    if (current_time - mod_time).total_seconds() > 3600:
                        try:
                            os.remove(file_path)
                        except Exception:
                            pass  # Si no se puede eliminar, continuar

        except Exception as e:
            print(f"Error limpiando imágenes temporales: {e}")

    def validate_employee_data_for_ui(self, form_data):
        """
        Valida datos de empleado desde la UI sin guardar

        Args:
            form_data (dict): Datos del formulario

        Returns:
            tuple: (is_valid, errors_dict)
        """
        errors = {}

        try:
            # No incluir validación de imagen en validación de UI
            validation_data = form_data.copy()
            validation_data.pop('photo_path', None)
            validation_data.pop('update_image', None)

            self._validate_and_clean_employee_data(**validation_data)
        except Exception as e:
            error_msg = str(e)

            if "Apellido" in error_msg:
                errors['last_name'] = error_msg
            elif "Nombre" in error_msg:
                errors['first_name'] = error_msg
            elif "Fecha de Nacimiento" in error_msg:
                errors['birth_date'] = error_msg
            elif "Notas" in error_msg:
                errors['notes'] = error_msg
            elif "Imagen" in error_msg:
                errors['photo'] = error_msg
            else:
                errors['general'] = error_msg

        return len(errors) == 0, errors

    def get_employee_summary(self, employee_id):
        """
        Obtiene un resumen del empleado con información adicional

        Args:
            employee_id (int): ID del empleado

        Returns:
            dict: Resumen del empleado
        """
        try:
            employee = self.get_by_id(employee_id)
            image_info = self.get_employee_image_data(employee_id)

            # Agregar información adicional al resumen
            summary = employee.copy()
            summary.update(image_info)

            summary['HasBirthDate'] = bool(employee.get('BirthDate'))
            summary['HasNotes'] = bool(employee.get('Notes'))
            summary['IsComplete'] = all([
                employee.get('LastName'),
                employee.get('FirstName'),
                employee.get('BirthDate')
            ])

            return summary

        except Exception as e:
            raise DatabaseOperationError(f"Error obteniendo resumen del empleado: {str(e)}")