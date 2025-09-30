"""
Vista específica para la gestión de clientes
"""
import tkinter as tk
from tkinter import ttk
from views.base_view import BaseView
from utils.helpers import UIHelpers, safe_str


class CustomerView(BaseView):
    """Vista específica para clientes"""

    def __init__(self, parent_frame, controller):
        self.form_title = "GESTIÓN DE CLIENTES"
        self.entity_name = "Cliente"
        super().__init__(parent_frame, controller)

    def _create_form_fields(self):
        """Crea los campos específicos del formulario de clientes"""

        # Campo CustomerID
        self.create_form_field(1, "CustomerID:", "customer_id")

        # Campo CustomerName (requerido)
        self.create_form_field(2, "Nombre del Cliente*:", "customer_name")

        # Campo ContactName
        self.create_form_field(3, "Nombre de Contacto:", "contact_name")

        # Campo Address
        self.create_form_field(4, "Dirección:", "address")

        # Campo City
        self.create_form_field(5, "Ciudad:", "city")

        # Campo PostalCode
        self.create_form_field(6, "Código Postal:", "postal_code")

        # Campo Country
        self.create_form_field(7, "País:", "country")

        # Etiqueta de campos requeridos
        required_label = tk.Label(
            self.form_frame,
            text="* Campos requeridos",
            font=("Arial", 9),
            fg="red"
        )
        required_label.grid(row=8, column=0, columnspan=2, sticky="w", pady=(10, 0))

        # Frame para búsquedas adicionales
        search_frame = tk.Frame(self.left_frame)
        search_frame.pack(pady=(20, 10))

        # Botones de búsqueda adicional
        btn_search_country = tk.Button(
            search_frame,
            text="Buscar por País",
            font=("Arial", 9),
            bg="#9C27B0",
            fg="white",
            width=12,
            command=self._search_by_country
        )
        btn_search_country.pack(side=tk.LEFT, padx=2)

        btn_search_city = tk.Button(
            search_frame,
            text="Buscar por Ciudad",
            font=("Arial", 9),
            bg="#673AB7",
            fg="white",
            width=12,
            command=self._search_by_city
        )
        btn_search_city.pack(side=tk.LEFT, padx=2)

        btn_show_all = tk.Button(
            search_frame,
            text="Mostrar Todos",
            font=("Arial", 9),
            bg="#607D8B",
            fg="white",
            width=12,
            command=self._refresh_list
        )
        btn_show_all.pack(side=tk.LEFT, padx=2)

    def _create_treeview(self, parent):
        """Crea el TreeView específico para clientes"""
        columns = ('ID', 'Cliente', 'Contacto', 'Dirección', 'Ciudad', 'CP', 'País')

        self.tree = ttk.Treeview(parent, columns=columns, show='headings', height=20)

        # Configurar headers
        self.tree.heading('ID', text='ID')
        self.tree.heading('Cliente', text='Nombre del Cliente')
        self.tree.heading('Contacto', text='Contacto')
        self.tree.heading('Dirección', text='Dirección')
        self.tree.heading('Ciudad', text='Ciudad')
        self.tree.heading('CP', text='C.P.')
        self.tree.heading('País', text='País')

        # Configurar anchos de columnas
        self.tree.column('ID', width=50, anchor='center')
        self.tree.column('Cliente', width=180, anchor='w')
        self.tree.column('Contacto', width=150, anchor='w')
        self.tree.column('Dirección', width=150, anchor='w')
        self.tree.column('Ciudad', width=100, anchor='w')
        self.tree.column('CP', width=80, anchor='center')
        self.tree.column('País', width=100, anchor='w')

        # Configurar colores alternados
        self.tree.tag_configure('oddrow', background='#f0f0f0')
        self.tree.tag_configure('evenrow', background='white')

        # Bind del evento de selección
        self.tree.bind('<<TreeviewSelect>>', self._on_tree_select)

        self.tree.pack(fill="both", expand=True)

    def _get_form_data(self):
        """Obtiene los datos del formulario de clientes"""
        return {
            'customer_name': self.get_field_value('customer_name'),
            'contact_name': self.get_field_value('contact_name'),
            'address': self.get_field_value('address'),
            'city': self.get_field_value('city'),
            'postal_code': self.get_field_value('postal_code'),
            'country': self.get_field_value('country')
        }

    def _populate_form(self, data):
        """Puebla el formulario con datos de un cliente"""
        if not data:
            return

        # Limpiar formulario primero
        self._clear_form()

        # Poblar campos
        self.set_field_value('customer_id', data.get('CustomerID', ''))
        self.set_field_value('customer_name', data.get('CustomerName', ''))
        self.set_field_value('contact_name', data.get('ContactName', ''))
        self.set_field_value('address', data.get('Address', ''))
        self.set_field_value('city', data.get('City', ''))
        self.set_field_value('postal_code', data.get('PostalCode', ''))
        self.set_field_value('country', data.get('Country', ''))

    def _tree_values_to_dict(self, values):
        """Convierte valores del TreeView a diccionario"""
        if len(values) >= 7:
            return {
                'CustomerID': values[0],
                'CustomerName': values[1],
                'ContactName': values[2] if values[2] else '',
                'Address': values[3] if values[3] else '',
                'City': values[4] if values[4] else '',
                'PostalCode': values[5] if values[5] else '',
                'Country': values[6] if values[6] else ''
            }
        return {}

    def _entity_to_tree_values(self, entity):
        """Convierte una entidad cliente a valores para el TreeView"""
        return (
            safe_str(entity.get('CustomerID', '')),
            safe_str(entity.get('CustomerName', '')),
            safe_str(entity.get('ContactName', '')),
            safe_str(entity.get('Address', '')),
            safe_str(entity.get('City', '')),
            safe_str(entity.get('PostalCode', '')),
            safe_str(entity.get('Country', ''))
        )

    def _get_entity_id_from_form(self):
        """Obtiene el ID del cliente desde el formulario"""
        customer_id = self.get_field_value('customer_id')
        try:
            return int(customer_id) if customer_id else None
        except ValueError:
            return None

    def _refresh_list(self):
        """Actualiza la lista de clientes con colores alternados"""
        try:
            # Limpiar TreeView
            for item in self.tree.get_children():
                self.tree.delete(item)

            # Cargar datos
            customers = self.controller.get_all()

            for index, customer in enumerate(customers):
                values = self._entity_to_tree_values(customer)

                # Alternar colores de filas
                tag = 'evenrow' if index % 2 == 0 else 'oddrow'

                self.tree.insert('', 'end', values=values, tags=(tag,))

        except Exception as e:
            UIHelpers.show_error_message("Error", f"Error cargando clientes: {str(e)}")

    def _on_search(self):
        """Sobrescribe la búsqueda para incluir búsqueda por término"""
        customer_id = self.get_field_value('customer_id')
        customer_name = self.get_field_value('customer_name')

        try:
            # Si hay ID, buscar por ID
            if customer_id and customer_id.strip():
                entity_id = int(customer_id.strip())
                data = self.controller.get_by_id(entity_id)
                if data:
                    self._populate_form(data)
                else:
                    UIHelpers.show_error_message("No encontrado", "Cliente no encontrado")

            # Si hay nombre pero no ID, buscar por nombre
            elif customer_name and customer_name.strip():
                results = self.controller.search(customer_name.strip())
                if results:
                    # Actualizar lista con resultados
                    self._update_tree_with_search_results(results)
                    UIHelpers.show_success_message("Búsqueda", f"Se encontraron {len(results)} cliente(s)")
                else:
                    UIHelpers.show_error_message("No encontrado", "No se encontraron clientes con ese nombre")

            else:
                UIHelpers.show_error_message("Error", "Ingrese un ID o nombre de cliente para buscar")

        except ValueError:
            UIHelpers.show_error_message("Error", "El ID del cliente debe ser un número válido")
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

    def _search_by_country(self):
        """Busca clientes por país usando el valor del campo country"""
        country = self.get_field_value('country')

        if not country or not country.strip():
            UIHelpers.show_error_message("Error", "Ingrese un país en el campo País para buscar")
            return

        try:
            customers = self.controller.get_by_country(country.strip())
            if customers:
                self._update_tree_with_search_results(customers)
                UIHelpers.show_success_message("Búsqueda", f"Se encontraron {len(customers)} cliente(s) en {country}")
            else:
                UIHelpers.show_error_message("No encontrado", f"No se encontraron clientes en {country}")
        except Exception as e:
            UIHelpers.show_error_message("Error", f"Error buscando por país: {str(e)}")

    def _search_by_city(self):
        """Busca clientes por ciudad usando el valor del campo city"""
        city = self.get_field_value('city')

        if not city or not city.strip():
            UIHelpers.show_error_message("Error", "Ingrese una ciudad en el campo Ciudad para buscar")
            return

        try:
            customers = self.controller.get_by_city(city.strip())
            if customers:
                self._update_tree_with_search_results(customers)
                UIHelpers.show_success_message("Búsqueda", f"Se encontraron {len(customers)} cliente(s) en {city}")
            else:
                UIHelpers.show_error_message("No encontrado", f"No se encontraron clientes en {city}")
        except Exception as e:
            UIHelpers.show_error_message("Error", f"Error buscando por ciudad: {str(e)}")

    def show_countries_list(self):
        """Muestra una ventana con la lista de países disponibles"""
        try:
            countries = self.controller.get_countries()
            if not countries:
                UIHelpers.show_error_message("Sin datos", "No hay países registrados")
                return

            # Crear ventana de diálogo
            countries_window = tk.Toplevel(self.parent_frame)
            countries_window.title("Países Disponibles")
            countries_window.geometry("300x400")
            countries_window.transient(self.parent_frame)
            countries_window.grab_set()

            # Centrar ventana
            UIHelpers.center_window(countries_window, 300, 400)

            # Lista de países
            tk.Label(countries_window, text="Países con clientes:", font=("Arial", 12, "bold")).pack(pady=10)

            listbox_frame = tk.Frame(countries_window)
            listbox_frame.pack(fill="both", expand=True, padx=10, pady=10)

            listbox = tk.Listbox(listbox_frame, font=("Arial", 10))
            scrollbar = ttk.Scrollbar(listbox_frame, orient="vertical", command=listbox.yview)
            listbox.configure(yscrollcommand=scrollbar.set)

            for country in sorted(countries):
                listbox.insert(tk.END, country)

            listbox.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")

            # Botón para seleccionar país
            def select_country():
                selection = listbox.curselection()
                if selection:
                    selected_country = listbox.get(selection[0])
                    self.set_field_value('country', selected_country)
                    countries_window.destroy()
                    self._search_by_country()

            tk.Button(
                countries_window,
                text="Seleccionar y Buscar",
                command=select_country,
                bg="#4CAF50",
                fg="white",
                font=("Arial", 10)
            ).pack(pady=10)

            tk.Button(
                countries_window,
                text="Cerrar",
                command=countries_window.destroy,
                bg="#f44336",
                fg="white",
                font=("Arial", 10)
            ).pack(pady=5)

        except Exception as e:
            UIHelpers.show_error_message("Error", f"Error mostrando países: {str(e)}")

    def validate_form_data(self):
        """
        Valida los datos del formulario en tiempo real

        Returns:
            bool: True si los datos son válidos
        """
        form_data = self._get_form_data()
        is_valid, errors = self.controller.validate_customer_data_for_ui(form_data)

        if not is_valid:
            # Mostrar primer error encontrado
            first_error = next(iter(errors.values()))
            UIHelpers.show_error_message("Error de Validación", first_error)

        return is_valid

    def _clear_form(self):
        """Limpia el formulario y resetea validaciones"""
        super()._clear_form()

        # Enfocar el primer campo
        self.focus_field('customer_name')

    def export_customers_summary(self):
        """Exporta un resumen de clientes (funcionalidad futura)"""
        try:
            customers = self.controller.get_all()
            countries = {}
            cities = {}

            for customer in customers:
                country = customer.get('Country', 'Sin especificar')
                city = customer.get('City', 'Sin especificar')

                countries[country] = countries.get(country, 0) + 1
                cities[city] = cities.get(city, 0) + 1

            # Crear ventana de resumen
            summary_window = tk.Toplevel(self.parent_frame)
            summary_window.title("Resumen de Clientes")
            summary_window.geometry("500x400")
            summary_window.transient(self.parent_frame)

            UIHelpers.center_window(summary_window, 500, 400)

            # Texto del resumen
            summary_text = tk.Text(summary_window, font=("Arial", 10), wrap=tk.WORD)
            scrollbar = ttk.Scrollbar(summary_window, orient="vertical", command=summary_text.yview)
            summary_text.configure(yscrollcommand=scrollbar.set)

            # Contenido del resumen
            content = f"RESUMEN DE CLIENTES\n"
            content += f"{'=' * 50}\n\n"
            content += f"Total de clientes: {len(customers)}\n\n"

            content += f"DISTRIBUCIÓN POR PAÍSES:\n"
            content += f"{'-' * 30}\n"
            for country, count in sorted(countries.items()):
                content += f"{country}: {count} cliente(s)\n"

            content += f"\nDISTRIBUCIÓN POR CIUDADES (Top 10):\n"
            content += f"{'-' * 30}\n"
            sorted_cities = sorted(cities.items(), key=lambda x: x[1], reverse=True)[:10]
            for city, count in sorted_cities:
                content += f"{city}: {count} cliente(s)\n"

            summary_text.insert('1.0', content)
            summary_text.config(state='disabled')

            summary_text.pack(side="left", fill="both", expand=True, padx=10, pady=10)
            scrollbar.pack(side="right", fill="y", pady=10)

        except Exception as e:
            UIHelpers.show_error_message("Error", f"Error generando resumen: {str(e)}")