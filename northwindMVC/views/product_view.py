"""
Vista específica para la gestión de productos
"""
import tkinter as tk
from tkinter import ttk
from views.base_view import BaseView
from utils.helpers import UIHelpers, safe_str


class ProductView(BaseView):
    """Vista específica para productos"""

    def __init__(self, parent_frame, controller):
        self.form_title = "GESTIÓN DE PRODUCTOS"
        self.entity_name = "Producto"
        super().__init__(parent_frame, controller)

    def _create_form_fields(self):
        """Crea los campos específicos del formulario de productos"""

        # Campo ProductID
        self.create_form_field(1, "ProductID:", "product_id")

        # Campo ProductName (requerido)
        self.create_form_field(2, "Nombre del Producto*:", "product_name")

        # Campo SupplierID
        self.create_form_field(3, "ID Proveedor:", "supplier_id")

        # Campo CategoryID
        self.create_form_field(4, "ID Categoría:", "category_id")

        # Campo Unit
        self.create_form_field(5, "Unidad:", "unit")

        # Campo Price
        self.create_form_field(6, "Precio:", "price")

        # Etiqueta de campos requeridos
        required_label = tk.Label(
            self.form_frame,
            text="* Campos requeridos",
            font=("Arial", 9),
            fg="red"
        )
        required_label.grid(row=7, column=0, columnspan=2, sticky="w", pady=(10, 0))

    def _create_treeview(self, parent):
        """Crea el TreeView específico para productos"""
        columns = ('ID', 'Nombre', 'Proveedor', 'Categoría', 'Unidad', 'Precio')

        self.tree = ttk.Treeview(parent, columns=columns, show='headings', height=20)

        # Configurar headers
        self.tree.heading('ID', text='ID')
        self.tree.heading('Nombre', text='Nombre del Producto')
        self.tree.heading('Proveedor', text='ID Proveedor')
        self.tree.heading('Categoría', text='ID Categoría')
        self.tree.heading('Unidad', text='Unidad')
        self.tree.heading('Precio', text='Precio')

        # Configurar anchos de columnas
        self.tree.column('ID', width=50, anchor='center')
        self.tree.column('Nombre', width=200, anchor='w')
        self.tree.column('Proveedor', width=80, anchor='center')
        self.tree.column('Categoría', width=80, anchor='center')
        self.tree.column('Unidad', width=100, anchor='w')
        self.tree.column('Precio', width=80, anchor='e')

        # Configurar colores alternados
        self.tree.tag_configure('oddrow', background='#f0f0f0')
        self.tree.tag_configure('evenrow', background='white')

        # Bind del evento de selección
        self.tree.bind('<<TreeviewSelect>>', self._on_tree_select)

        self.tree.pack(fill="both", expand=True)

    def _get_form_data(self):
        """Obtiene los datos del formulario de productos"""
        return {
            'product_name': self.get_field_value('product_name'),
            'supplier_id': self.get_field_value('supplier_id'),
            'category_id': self.get_field_value('category_id'),
            'unit': self.get_field_value('unit'),
            'price': self.get_field_value('price')
        }

    def _populate_form(self, data):
        """Puebla el formulario con datos de un producto"""
        if not data:
            return

        # Limpiar formulario primero
        self._clear_form()

        # Poblar campos
        self.set_field_value('product_id', data.get('ProductID', ''))
        self.set_field_value('product_name', data.get('ProductName', ''))
        self.set_field_value('supplier_id', data.get('SupplierID', ''))
        self.set_field_value('category_id', data.get('CategoryID', ''))
        self.set_field_value('unit', data.get('Unit', ''))
        self.set_field_value('price', data.get('Price', ''))

    def _tree_values_to_dict(self, values):
        """Convierte valores del TreeView a diccionario"""
        if len(values) >= 6:
            return {
                'ProductID': values[0],
                'ProductName': values[1],
                'SupplierID': values[2] if values[2] else '',
                'CategoryID': values[3] if values[3] else '',
                'Unit': values[4] if values[4] else '',
                'Price': values[5] if values[5] else ''
            }
        return {}

    def _entity_to_tree_values(self, entity):
        """Convierte una entidad producto a valores para el TreeView"""
        price_str = ""
        if entity.get('Price') is not None:
            try:
                price_str = f"${float(entity['Price']):,.2f}"
            except (ValueError, TypeError):
                price_str = str(entity.get('Price', ''))

        return (
            safe_str(entity.get('ProductID', '')),
            safe_str(entity.get('ProductName', '')),
            safe_str(entity.get('SupplierID', '')),
            safe_str(entity.get('CategoryID', '')),
            safe_str(entity.get('Unit', '')),
            price_str
        )

    def _get_entity_id_from_form(self):
        """Obtiene el ID del producto desde el formulario"""
        product_id = self.get_field_value('product_id')
        try:
            return int(product_id) if product_id else None
        except ValueError:
            return None

    def _refresh_list(self):
        """Actualiza la lista de productos con colores alternados"""
        try:
            # Limpiar TreeView
            for item in self.tree.get_children():
                self.tree.delete(item)

            # Cargar datos
            products = self.controller.get_all()

            for index, product in enumerate(products):
                values = self._entity_to_tree_values(product)

                # Alternar colores de filas
                tag = 'evenrow' if index % 2 == 0 else 'oddrow'

                self.tree.insert('', 'end', values=values, tags=(tag,))

        except Exception as e:
            UIHelpers.show_error_message("Error", f"Error cargando productos: {str(e)}")

    def _on_search(self):
        """Sobrescribe la búsqueda para incluir búsqueda por término"""
        product_id = self.get_field_value('product_id')
        product_name = self.get_field_value('product_name')

        try:
            # Si hay ID, buscar por ID
            if product_id and product_id.strip():
                entity_id = int(product_id.strip())
                data = self.controller.get_by_id(entity_id)
                if data:
                    self._populate_form(data)
                else:
                    UIHelpers.show_error_message("No encontrado", "Producto no encontrado")

            # Si hay nombre pero no ID, buscar por nombre
            elif product_name and product_name.strip():
                results = self.controller.search(product_name.strip())
                if results:
                    # Actualizar lista con resultados
                    self._update_tree_with_search_results(results)
                    UIHelpers.show_success_message("Búsqueda", f"Se encontraron {len(results)} producto(s)")
                else:
                    UIHelpers.show_error_message("No encontrado", "No se encontraron productos con ese nombre")

            else:
                UIHelpers.show_error_message("Error", "Ingrese un ID o nombre de producto para buscar")

        except ValueError:
            UIHelpers.show_error_message("Error", "El ID del producto debe ser un número válido")
        except Exception as e:
            UIHelpers.show_error_message("Error", f"Error en búsqueda: {str(e)}")

    def _update_tree_with_search_results(self, results):
        """Actualiza el TreeView con resultados de búsqueda"""
        # Limpiar TreeView
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Agregar resultados (pueden tener estructura diferente para búsquedas)
        for index, result in enumerate(results):
            if 'SupplierName' in result:  # Resultado de búsqueda con nombres
                values = (
                    safe_str(result.get('ProductID', '')),
                    safe_str(result.get('ProductName', '')),
                    safe_str(result.get('SupplierName', '')),  # Nombre en lugar de ID
                    safe_str(result.get('CategoryName', '')),  # Nombre en lugar de ID
                    safe_str(result.get('Unit', '')),
                    f"${float(result.get('Price', 0)):,.2f}" if result.get('Price') else ""
                )
            else:  # Resultado normal
                values = self._entity_to_tree_values(result)

            # Alternar colores
            tag = 'evenrow' if index % 2 == 0 else 'oddrow'
            self.tree.insert('', 'end', values=values, tags=(tag,))

    def search_by_category(self, category_id):
        """
        Busca productos por categoría

        Args:
            category_id (int): ID de la categoría
        """
        try:
            products = self.controller.get_by_category(category_id)
            if products:
                self._update_tree_with_search_results(products)
                UIHelpers.show_success_message("Búsqueda",
                                               f"Se encontraron {len(products)} producto(s) en la categoría")
            else:
                UIHelpers.show_error_message("No encontrado", "No se encontraron productos en esa categoría")
        except Exception as e:
            UIHelpers.show_error_message("Error", f"Error buscando por categoría: {str(e)}")

    def search_by_supplier(self, supplier_id):
        """
        Busca productos por proveedor

        Args:
            supplier_id (int): ID del proveedor
        """
        try:
            products = self.controller.get_by_supplier(supplier_id)
            if products:
                self._update_tree_with_search_results(products)
                UIHelpers.show_success_message("Búsqueda", f"Se encontraron {len(products)} producto(s) del proveedor")
            else:
                UIHelpers.show_error_message("No encontrado", "No se encontraron productos de ese proveedor")
        except Exception as e:
            UIHelpers.show_error_message("Error", f"Error buscando por proveedor: {str(e)}")

    def show_low_price_products(self):
        """Muestra productos con precio bajo"""
        try:
            products = self.controller.get_low_price_products(threshold=20.0)
            if products:
                self._update_tree_with_search_results(products)
                UIHelpers.show_success_message("Filtro", f"Se encontraron {len(products)} producto(s) con precio bajo")
            else:
                UIHelpers.show_error_message("No encontrado", "No se encontraron productos con precio bajo")
        except Exception as e:
            UIHelpers.show_error_message("Error", f"Error filtrando productos: {str(e)}")

    def validate_form_data(self):
        """
        Valida los datos del formulario en tiempo real

        Returns:
            bool: True si los datos son válidos
        """
        form_data = self._get_form_data()
        is_valid, errors = self.controller.validate_product_data_for_ui(form_data)

        if not is_valid:
            # Mostrar primer error encontrado
            first_error = next(iter(errors.values()))
            UIHelpers.show_error_message("Error de Validación", first_error)

        return is_valid

    def _clear_form(self):
        """Limpia el formulario y resetea validaciones"""
        super()._clear_form()

        # Enfocar el primer campo
        self.focus_field('product_name')