"""
Controlador para la gestión de productos
"""
from controllers.base_controller import BaseController
from utils.exceptions import DatabaseOperationError
from utils.validators import Validator
from utils.helpers import safe_float, safe_str


class ProductController(BaseController):
    """Controlador específico para productos"""

    def __init__(self, product_model):
        super().__init__(product_model)
        self.required_fields = ['product_name']
        self.string_fields = ['product_name', 'unit']

    def create(self, product_name=None, supplier_id=None, category_id=None, unit=None, price=None):
        """
        Crea un nuevo producto

        Args:
            product_name (str): Nombre del producto
            supplier_id (str/int): ID del proveedor
            category_id (str/int): ID de la categoría
            unit (str): Unidad de medida
            price (str/float): Precio

        Returns:
            int: ID del producto creado
        """
        data = {
            'product_name': product_name,
            'supplier_id': supplier_id,
            'category_id': category_id,
            'unit': unit,
            'price': price
        }
        return super().create(**data)

    def update(self, product_id, product_name=None, supplier_id=None,
               category_id=None, unit=None, price=None):
        """
        Actualiza un producto existente

        Args:
            product_id (int): ID del producto
            product_name (str): Nombre del producto
            supplier_id (str/int): ID del proveedor
            category_id (str/int): ID de la categoría
            unit (str): Unidad de medida
            price (str/float): Precio

        Returns:
            bool: True si se actualizó correctamente
        """
        data = {
            'product_name': product_name,
            'supplier_id': supplier_id,
            'category_id': category_id,
            'unit': unit,
            'price': price
        }
        return super().update(product_id, **data)

    def _preprocess_create_data(self, **kwargs):
        """Pre-procesa los datos antes de crear un producto"""
        return self._validate_and_clean_product_data(**kwargs)

    def _preprocess_update_data(self, entity_id, **kwargs):
        """Pre-procesa los datos antes de actualizar un producto"""
        return self._validate_and_clean_product_data(**kwargs)

    def _validate_and_clean_product_data(self, **kwargs):
        """
        Valida y limpia los datos del producto

        Returns:
            dict: Datos validados y limpiados
        """
        cleaned_data = {}

        # Validar nombre del producto (requerido)
        product_name = kwargs.get('product_name', '')
        if isinstance(product_name, str):
            product_name = product_name.strip()

        cleaned_data['product_name'] = Validator.validate_required(
            safe_str(product_name), "Nombre del Producto"
        )

        # Validar y limpiar supplier_id (opcional)
        supplier_id = kwargs.get('supplier_id')
        if supplier_id:
            cleaned_data['supplier_id'] = Validator.validate_integer(
                safe_str(supplier_id), "ID del Proveedor", allow_empty=True, min_value=1
            )
        else:
            cleaned_data['supplier_id'] = None

        # Validar y limpiar category_id (opcional)
        category_id = kwargs.get('category_id')
        if category_id:
            cleaned_data['category_id'] = Validator.validate_integer(
                safe_str(category_id), "ID de la Categoría", allow_empty=True, min_value=1
            )
        else:
            cleaned_data['category_id'] = None

        # Validar y limpiar unit (opcional)
        unit = kwargs.get('unit', '')
        cleaned_data['unit'] = Validator.validate_string_length(
            safe_str(unit), "Unidad", max_length=25, allow_empty=True
        )

        # Validar y limpiar price (opcional)
        price = kwargs.get('price')
        if price:
            cleaned_data['price'] = Validator.validate_price(
                safe_str(price), "Precio", allow_empty=True
            )
        else:
            cleaned_data['price'] = None

        return cleaned_data

    def _postprocess_get_data(self, entity_data):
        """Post-procesa los datos obtenidos de un producto"""
        if not entity_data:
            return entity_data

        # Formatear precio para mostrar
        if 'Price' in entity_data and entity_data['Price'] is not None:
            try:
                entity_data['FormattedPrice'] = f"${float(entity_data['Price']):,.2f}"
            except (ValueError, TypeError):
                entity_data['FormattedPrice'] = "$0.00"
        else:
            entity_data['FormattedPrice'] = "$0.00"

        # Asegurar que los campos tengan valores por defecto
        entity_data['ProductName'] = entity_data.get('ProductName', '')
        entity_data['Unit'] = entity_data.get('Unit', '')
        entity_data['SupplierID'] = entity_data.get('SupplierID', '')
        entity_data['CategoryID'] = entity_data.get('CategoryID', '')

        return entity_data

    def get_by_category(self, category_id):
        """
        Obtiene productos por categoría

        Args:
            category_id (int): ID de la categoría

        Returns:
            list: Lista de productos de la categoría
        """
        try:
            validated_id = Validator.validate_integer(
                str(category_id), "ID de Categoría", allow_empty=False, min_value=1
            )

            products = self.model.get_by_category(validated_id)

            # Post-procesar cada producto
            processed_products = []
            for product in products:
                processed_product = self._postprocess_get_data(product)
                processed_products.append(processed_product)

            return processed_products

        except Exception as e:
            raise DatabaseOperationError(f"Error obteniendo productos por categoría: {str(e)}")

    def get_by_supplier(self, supplier_id):
        """
        Obtiene productos por proveedor

        Args:
            supplier_id (int): ID del proveedor

        Returns:
            list: Lista de productos del proveedor
        """
        try:
            validated_id = Validator.validate_integer(
                str(supplier_id), "ID de Proveedor", allow_empty=False, min_value=1
            )

            products = self.model.get_by_supplier(validated_id)

            # Post-procesar cada producto
            processed_products = []
            for product in products:
                processed_product = self._postprocess_get_data(product)
                processed_products.append(processed_product)

            return processed_products

        except Exception as e:
            raise DatabaseOperationError(f"Error obteniendo productos por proveedor: {str(e)}")

    def get_low_price_products(self, threshold=10.0):
        """
        Obtiene productos con precio bajo

        Args:
            threshold (float): Precio umbral

        Returns:
            list: Lista de productos con precio bajo
        """
        try:
            validated_threshold = Validator.validate_price(
                str(threshold), "Precio umbral", allow_empty=False
            )

            products = self.model.get_low_stock_products(validated_threshold)

            # Post-procesar cada producto
            processed_products = []
            for product in products:
                processed_product = self._postprocess_get_data(product)
                processed_products.append(processed_product)

            return processed_products

        except Exception as e:
            raise DatabaseOperationError(f"Error obteniendo productos con precio bajo: {str(e)}")

    def validate_product_data_for_ui(self, form_data):
        """
        Valida datos de producto desde la UI sin guardar
        Útil para validación en tiempo real

        Args:
            form_data (dict): Datos del formulario

        Returns:
            tuple: (is_valid, errors_dict)
        """
        errors = {}

        try:
            self._validate_and_clean_product_data(**form_data)
        except Exception as e:
            error_msg = str(e)

            # Parsear el mensaje de error para extraer el campo
            if "Nombre del Producto" in error_msg:
                errors['product_name'] = error_msg
            elif "ID del Proveedor" in error_msg:
                errors['supplier_id'] = error_msg
            elif "ID de la Categoría" in error_msg:
                errors['category_id'] = error_msg
            elif "Unidad" in error_msg:
                errors['unit'] = error_msg
            elif "Precio" in error_msg:
                errors['price'] = error_msg
            else:
                errors['general'] = error_msg

        return len(errors) == 0, errors

    def get_product_summary(self, product_id):
        """
        Obtiene un resumen del producto con información adicional

        Args:
            product_id (int): ID del producto

        Returns:
            dict: Resumen del producto
        """
        try:
            product = self.get_by_id(product_id)

            # Agregar información adicional al resumen
            summary = product.copy()
            summary['HasSupplier'] = bool(product.get('SupplierID'))
            summary['HasCategory'] = bool(product.get('CategoryID'))
            summary['HasPrice'] = bool(product.get('Price'))
            summary['IsComplete'] = all([
                product.get('ProductName'),
                product.get('SupplierID'),
                product.get('CategoryID'),
                product.get('Price')
            ])

            return summary

        except Exception as e:
            raise DatabaseOperationError(f"Error obteniendo resumen del producto: {str(e)}")