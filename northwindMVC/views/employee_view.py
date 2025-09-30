"""
Vista específica para la gestión de empleados con manejo de imágenes
"""
import tkinter as tk
from tkinter import ttk
from views.base_view import BaseView
from utils.helpers import UIHelpers, safe_str, ImageProcessor
from utils.exceptions import ValidationError


class EmployeeView(BaseView):
    """Vista específica para empleados"""

    def __init__(self, parent_frame, controller):
        self.form_title = "GESTIÓN DE EMPLEADOS"
        self.entity_name = "Cliente"
        self.current_image_path = None
        self.image_updated = False
        super().__init__(parent_frame, controller)

    def _create_form_fields(self):
        """Crea los campos específicos del formulario de empleados"""

        # Campo EmployeeID
        self.create_form_field(1, "EmployeeID:", "employee_id")

        # Campo LastName (requerido)
        self.create_form_field(2, "Apellido*:", "last_name")

        # Campo FirstName (requerido)
        self.create_form_field(3, "Nombre*:", "first_name")

        # Campo BirthDate
        self.create_form_field(4, "Fecha Nacimiento (YYYY-MM-DD):", "birth_date")

        # Campo Notes como Text widget
        tk.Label(self.form_frame, text="Notas:", font=("Arial", 12)).grid(
            row=6, column=0, sticky="nw", padx=(0, 10), pady=8
        )
        notes_field = tk.Text(
            self.form_frame,
            width=25,
            height=4,
            font=("Arial", 12),
            relief="solid",
            bd=1
        )
        notes_field.grid(row=6, column=1, sticky="w", pady=8)
        self.form_fields['notes'] = notes_field

        # Sección de imagen
        self._create_image_section()

        # Etiqueta de campos requeridos
        required_label = tk.Label(
            self.form_frame,
            text="* Campos requeridos",
            font=("Arial", 9),
            fg="red"
        )
        required_label.grid(row=9, column=0, columnspan=2, sticky="w", pady=(10, 0))

    def _create_image_section(self):
        """Crea la sección de manejo de imágenes"""
        # Etiqueta para la imagen
        tk.Label(self.form_frame, text="Foto:", font=("Arial", 12)).grid(
            row=5, column=0, sticky="nw", padx=(0, 10), pady=8
        )

        # Frame para la imagen y controles
        image_frame = tk.Frame(self.form_frame)
        image_frame.grid(row=5, column=1, sticky="w", pady=8)

        # Canvas para mostrar la imagen
        self.image_canvas = tk.Canvas(
            image_frame,
            width=120,
            height=120,
            bg="white",
            relief="solid",
            bd=1
        )
        self.image_canvas.pack(pady=(0, 5))

        # Frame para botones de imagen
        image_buttons_frame = tk.Frame(image_frame)
        image_buttons_frame.pack()

        # Botón para seleccionar imagen
        self.btn_select_image = tk.Button(
            image_buttons_frame,
            text="Seleccionar",
            font=("Arial", 8),
            bg="#2196F3",
            fg="white",
            width=10,
            command=self._select_image
        )
        self.btn_select_image.pack(side=tk.LEFT, padx=2)

        # Botón para limpiar imagen
        self.btn_clear_image = tk.Button(
            image_buttons_frame,
            text="Limpiar",
            font=("Arial", 8),
            bg="#f44336",
            fg="white",
            width=10,
            command=self._clear_image
        )
        self.btn_clear_image.pack(side=tk.LEFT, padx=2)

        # Mostrar imagen por defecto
        self._show_default_image()

    def _create_treeview(self, parent):
        """Crea el TreeView específico para empleados"""
        columns = ('ID', 'Apellido', 'Nombre', 'Fecha_Nac', 'Edad', 'Foto')

        self.tree = ttk.Treeview(parent, columns=columns, show='headings', height=20)

        # Configurar headers
        self.tree.heading('ID', text='ID')
        self.tree.heading('Apellido', text='Apellido')
        self.tree.heading('Nombre', text='Nombre')
        self.tree.heading('Fecha_Nac', text='F. Nacimiento')
        self.tree.heading('Edad', text='Edad')
        self.tree.heading('Foto', text='Foto')

        # Configurar anchos de columnas
        self.tree.column('ID', width=50, anchor='center')
        self.tree.column('Apellido', width=120, anchor='w')
        self.tree.column('Nombre', width=120, anchor='w')
        self.tree.column('Fecha_Nac', width=100, anchor='center')
        self.tree.column('Edad', width=60, anchor='center')
        self.tree.column('Foto', width=60, anchor='center')

        # Configurar colores alternados
        self.tree.tag_configure('oddrow', background='#f0f0f0')
        self.tree.tag_configure('evenrow', background='white')

        # Bind del evento de selección
        self.tree.bind('<<TreeviewSelect>>', self._on_tree_select)

        self.tree.pack(fill="both", expand=True)

    def _get_form_data(self):
        """Obtiene los datos del formulario de empleados"""
        return {
            'last_name': self.get_field_value('last_name'),
            'first_name': self.get_field_value('first_name'),
            'birth_date': self.get_field_value('birth_date'),
            'photo_path': self.current_image_path,
            'notes': self.get_field_value('notes'),
            'update_image': self.image_updated
        }

    def _populate_form(self, data):
        """Puebla el formulario con datos de un empleado"""
        if not data:
            return

        # Limpiar formulario primero
        self._clear_form()

        # Poblar campos básicos
        self.set_field_value('employee_id', data.get('EmployeeID', ''))
        self.set_field_value('last_name', data.get('LastName', ''))
        self.set_field_value('first_name', data.get('FirstName', ''))

        # Formatear fecha para el campo
        birth_date = data.get('BirthDate')
        if birth_date:
            try:
                from datetime import datetime
                if isinstance(birth_date, datetime):
                    formatted_date = birth_date.strftime("%Y-%m-%d")
                else:
                    formatted_date = str(birth_date)
                self.set_field_value('birth_date', formatted_date)
            except:
                self.set_field_value('birth_date', str(birth_date) if birth_date else '')

        self.set_field_value('notes', data.get('Notes', ''))

        # Cargar imagen del empleado
        self._load_employee_image(data.get('EmployeeID'))

    def _tree_values_to_dict(self, values):
        """Convierte valores del TreeView a diccionario"""
        if len(values) >= 6:
            return {
                'EmployeeID': values[0],
                'LastName': values[1],
                'FirstName': values[2],
                'BirthDate': values[3] if values[3] else '',
                'Age': values[4] if values[4] else '',
                'Photo': values[5] if values[5] else ''
            }
        return {}

    def _entity_to_tree_values(self, entity):
        """Convierte una entidad empleado a valores para el TreeView"""
        has_photo = "Sí" if entity.get('HasImage') else "No"
        age_str = str(entity.get('Age', '')) if entity.get('Age') is not None else ''

        return (
            safe_str(entity.get('EmployeeID', '')),
            safe_str(entity.get('LastName', '')),
            safe_str(entity.get('FirstName', '')),
            safe_str(entity.get('FormattedBirthDate', '')),
            age_str,
            has_photo
        )

    def _get_entity_id_from_form(self):
        """Obtiene el ID del empleado desde el formulario"""
        employee_id = self.get_field_value('employee_id')
        try:
            return int(employee_id) if employee_id else None
        except ValueError:
            return None

    def _select_image(self):
        """Abre diálogo para seleccionar imagen"""
        try:
            selected_file = UIHelpers.select_image_file(
                parent=self.parent_frame,
                title="Seleccionar foto del empleado"
            )

            if selected_file:
                # Procesar imagen seleccionada
                temp_path = self.controller.save_image_from_file_dialog(selected_file)
                if temp_path:
                    self.current_image_path = temp_path
                    self.image_updated = True

                    # Mostrar imagen en el canvas
                    self._display_image_in_canvas(temp_path)

                    UIHelpers.show_success_message("Imagen", "Imagen cargada correctamente")

        except ValidationError as e:
            UIHelpers.show_error_message("Error de Imagen", str(e))
        except Exception as e:
            UIHelpers.show_error_message("Error", f"Error seleccionando imagen: {str(e)}")

    def _clear_image(self):
        """Limpia la imagen seleccionada"""
        self.current_image_path = None
        self.image_updated = True
        self._show_default_image()

    def _show_default_image(self):
        """Muestra la imagen por defecto en el canvas"""
        try:
            # Limpiar canvas
            self.image_canvas.delete("all")

            # Mostrar texto por defecto
            self.image_canvas.create_text(
                60, 60,
                text="Sin Foto",
                font=("Arial", 10),
                fill="gray",
                anchor="center"
            )

        except Exception as e:
            print(f"Error mostrando imagen por defecto: {e}")

    def _display_image_in_canvas(self, image_path):
        """Muestra una imagen en el canvas"""
        try:
            if not image_path or not image_path.strip():
                self._show_default_image()
                return

            # Cargar imagen con PIL y Tkinter
            photo_image = ImageProcessor.load_image_for_tkinter(
                image_path,
                size=(118, 118)  # Tamaño del canvas menos borde
            )

            if photo_image:
                # Limpiar canvas
                self.image_canvas.delete("all")

                # Mostrar imagen centrada
                self.image_canvas.create_image(
                    60, 60,  # Centro del canvas
                    image=photo_image,
                    anchor="center"
                )

                # Guardar referencia para evitar que sea eliminada por garbage collector
                self.image_canvas.image = photo_image
            else:
                self._show_default_image()

        except Exception as e:
            print(f"Error mostrando imagen: {e}")
            self._show_default_image()

    def _load_employee_image(self, employee_id):
        """Carga la imagen de un empleado específico"""
        try:
            if not employee_id:
                self._show_default_image()
                return

            # Obtener información de imagen del controlador
            image_info = self.controller.get_employee_image_data(employee_id)

            if image_info.get('file_exists') and image_info.get('image_path'):
                self._display_image_in_canvas(image_info['image_path'])
            else:
                self._show_default_image()

            # Reset de flags de imagen
            self.current_image_path = None
            self.image_updated = False

        except Exception as e:
            print(f"Error cargando imagen del empleado: {e}")
            self._show_default_image()

    def _refresh_list(self):
        """Actualiza la lista de empleados con colores alternados"""
        try:
            # Limpiar TreeView
            for item in self.tree.get_children():
                self.tree.delete(item)

            # Cargar datos
            employees = self.controller.get_all()

            for index, employee in enumerate(employees):
                values = self._entity_to_tree_values(employee)

                # Alternar colores de filas
                tag = 'evenrow' if index % 2 == 0 else 'oddrow'

                self.tree.insert('', 'end', values=values, tags=(tag,))

        except Exception as e:
            UIHelpers.show_error_message("Error", f"Error cargando empleados: {str(e)}")

    def _on_search(self):
        """Sobrescribe la búsqueda para incluir búsqueda por término"""
        employee_id = self.get_field_value('employee_id')
        last_name = self.get_field_value('last_name')
        first_name = self.get_field_value('first_name')

        try:
            # Si hay ID, buscar por ID
            if employee_id and employee_id.strip():
                entity_id = int(employee_id.strip())
                data = self.controller.get_by_id(entity_id)
                if data:
                    self._populate_form(data)
                else:
                    UIHelpers.show_error_message("No encontrado", "Empleado no encontrado")

            # Si hay nombre o apellido, buscar por nombre
            elif (last_name and last_name.strip()) or (first_name and first_name.strip()):
                search_term = f"{first_name} {last_name}".strip()
                results = self.controller.search(search_term)
                if results:
                    # Actualizar lista con resultados
                    self._update_tree_with_search_results(results)
                    UIHelpers.show_success_message("Búsqueda", f"Se encontraron {len(results)} empleado(s)")
                else:
                    UIHelpers.show_error_message("No encontrado", "No se encontraron empleados con ese nombre")

            else:
                UIHelpers.show_error_message("Error", "Ingrese un ID, nombre o apellido para buscar")

        except ValueError:
            UIHelpers.show_error_message("Error", "El ID del empleado debe ser un número válido")
        except Exception as e:
            UIHelpers.show_error_message("Error", f"Error en búsqueda: {str(e)}")

    def _update_tree_with_search_results(self, results):
        """Actualiza el TreeView con resultados de búsqueda"""
        # Limpiar TreeView
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Agregar resultados
        for index, result in enumerate(results):
            values = self._entity_to_tree_values(result)

            # Alternar colores
            tag = 'evenrow' if index % 2 == 0 else 'oddrow'
            self.tree.insert('', 'end', values=values, tags=(tag,))

    def _on_save(self):
        """Sobrescribe el guardado para manejar imágenes"""
        try:
            data = self._get_form_data()
            result = self.controller.create(**data)
            if result:
                UIHelpers.show_success_message("Éxito", f"{self.entity_name} guardado correctamente")
                self._clear_form()
                self._refresh_list()

                # Limpiar archivos temporales
                self.controller.cleanup_temp_images()

        except ValidationError as e:
            UIHelpers.show_error_message("Error de Validación", str(e))
        except Exception as e:
            UIHelpers.show_error_message("Error", f"Error inesperado: {str(e)}")

    def _on_update(self):
        """Sobrescribe la actualización para manejar imágenes"""
        try:
            data = self._get_form_data()
            entity_id = self._get_entity_id_from_form()

            if not entity_id:
                UIHelpers.show_error_message("Error", f"Debe ingresar un ID de {self.entity_name} válido")
                return

            result = self.controller.update(entity_id, **data)
            if result:
                UIHelpers.show_success_message("Éxito", f"{self.entity_name} actualizado correctamente")
                self._refresh_list()

                # Recargar imagen actualizada
                self._load_employee_image(entity_id)

                # Limpiar archivos temporales
                self.controller.cleanup_temp_images()

        except ValidationError as e:
            UIHelpers.show_error_message("Error de Validación", str(e))
        except Exception as e:
            UIHelpers.show_error_message("Error", f"Error inesperado: {str(e)}")

    def validate_form_data(self):
        """
        Valida los datos del formulario en tiempo real

        Returns:
            bool: True si los datos son válidos
        """
        form_data = self._get_form_data()
        is_valid, errors = self.controller.validate_employee_data_for_ui(form_data)

        if not is_valid:
            # Mostrar primer error encontrado
            first_error = next(iter(errors.values()))
            UIHelpers.show_error_message("Error de Validación", first_error)

        return is_valid

    def _clear_form(self):
        """Limpia el formulario y resetea estado de imagen"""
        super()._clear_form()

        # Limpiar estado de imagen
        self.current_image_path = None
        self.image_updated = False
        self._show_default_image()

        # Enfocar el primer campo
        self.focus_field('last_name')

    def show_employee_details(self, employee_id):
        """Muestra una ventana con detalles completos del empleado"""
        try:
            employee = self.controller.get_by_id(employee_id)
            if not employee:
                UIHelpers.show_error_message("Error", "Empleado no encontrado")
                return

            # Crear ventana de detalles
            details_window = tk.Toplevel(self.parent_frame)
            details_window.title(f"Detalles - {employee.get('FullName', 'Empleado')}")
            details_window.geometry("600x500")
            details_window.transient(self.parent_frame)
            details_window.grab_set()

            UIHelpers.center_window(details_window, 600, 500)

            # Frame principal con scroll
            main_frame = tk.Frame(details_window)
            main_frame.pack(fill="both", expand=True, padx=10, pady=10)

            # Información básica
            info_frame = tk.Frame(main_frame)
            info_frame.pack(fill="x", pady=(0, 10))

            tk.Label(info_frame, text=f"EMPLEADO #{employee.get('EmployeeID')}",
                     font=("Arial", 14, "bold")).pack()

            tk.Label(info_frame, text=employee.get('FullName', ''),
                     font=("Arial", 12)).pack()

            if employee.get('Age'):
                tk.Label(info_frame, text=f"Edad: {employee.get('Age')} años",
                         font=("Arial", 10)).pack()

            # Imagen del empleado (más grande)
            image_frame = tk.Frame(main_frame)
            image_frame.pack(pady=10)

            image_canvas = tk.Canvas(image_frame, width=200, height=200, bg="white", relief="solid", bd=1)
            image_canvas.pack()

            # Cargar imagen del empleado
            image_info = self.controller.get_employee_image_data(employee_id)
            if image_info.get('file_exists'):
                photo_image = ImageProcessor.load_image_for_tkinter(
                    image_info['image_path'], size=(198, 198)
                )
                if photo_image:
                    image_canvas.create_image(100, 100, image=photo_image, anchor="center")
                    image_canvas.image = photo_image
                else:
                    image_canvas.create_text(100, 100, text="Sin Foto", font=("Arial", 12), fill="gray")
            else:
                image_canvas.create_text(100, 100, text="Sin Foto", font=("Arial", 12), fill="gray")

            # Notas si existen
            if employee.get('Notes'):
                notes_frame = tk.Frame(main_frame)
                notes_frame.pack(fill="both", expand=True, pady=10)

                tk.Label(notes_frame, text="Notas:", font=("Arial", 10, "bold")).pack(anchor="w")

                notes_text = tk.Text(notes_frame, height=8, font=("Arial", 10), wrap=tk.WORD)
                notes_scroll = ttk.Scrollbar(notes_frame, orient="vertical", command=notes_text.yview)
                notes_text.configure(yscrollcommand=notes_scroll.set)

                notes_text.insert('1.0', employee.get('Notes', ''))
                notes_text.config(state='disabled')

                notes_text.pack(side="left", fill="both", expand=True)
                notes_scroll.pack(side="right", fill="y")

            # Botón cerrar
            tk.Button(
                main_frame,
                text="Cerrar",
                command=details_window.destroy,
                font=("Arial", 10),
                bg="#607D8B",
                fg="white",
                width=15
            ).pack(pady=10)

        except Exception as e:
            UIHelpers.show_error_message("Error", f"Error mostrando detalles: {str(e)}")

    def cleanup_on_close(self):
        """Limpia recursos al cerrar la vista"""
        try:
            # Limpiar imágenes temporales
            self.controller.cleanup_temp_images()
        except Exception as e:
            print(f"Error en limpieza: {e}")