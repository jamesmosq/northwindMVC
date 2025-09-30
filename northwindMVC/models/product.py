"""
Modelo para la entidad Product
"""
from models.base_model import BaseModel
from utils.exceptions import EntityNotFoundError, EntityInUseError
from utils.validators import Validator


class Product(BaseModel):
    """Modelo para gestionar productos"""

    def __init__(self, db_connection):
        super().__init__(db_connection)
        self.table_name = "Products"
        self.entity_name = "Producto"
        self.field_mapping = [
            'ProductID', 'ProductName', 'SupplierID',
            'CategoryID', 'Unit', 'Price'
        ]

    def create(self, product_name, supplier_id=None, category_id=None, unit=None, price=None):
        """
        Crea un nuevo producto

        Args:
            product_name (str): Nombre del producto (requerido)
            supplier_id (int): ID del proveedor (opcional)
            category_id (int): ID de la categoría (opcional)
            unit (str): Unidad de medida (opcional)
            price (float): Precio del producto (opcional)

        Returns:
            int: ID del producto creado

        Raises:
            ValidationError: Si los datos no son válidos
            DatabaseOperationError: Si hay error en la base de datos
        """
        # Validaciones
        validated_data = self._validate_product_data(
            product_name, supplier_id, category_id, unit, price
        )

        # Llamar procedimiento almacenado
        parameters = (
            validated_data['product_name'],
            validated_data['supplier_id'],
            validated_data['category_id'],
            validated_data['unit'],
            validated_data['price']
        )

        results = self.call_procedure('sp_InsertProduct', parameters)

        # Extraer el ID del producto creado del resultado
        if results and len(results) > 0:
            # El procedimiento devuelve el ID y un mensaje
            return results[0][0]  # Primer campo del primer resultado

        raise DatabaseOperationError("No se pudo obtener el ID del producto creado")

    def get_by_id(self, product_id):
        """
        Obtiene un producto por su ID

        Args:
            product_id (int): ID del producto

        Returns:
            dict: Datos del producto

        Raises:
            EntityNotFoundError: Si el producto no existe
        """
        # Validar ID
        validated_id = Validator.validate_integer(
            str(product_id), "ID del Producto", allow_empty=False, min_value=1
        )

        results = self.call_procedure('sp_GetProduct', (validated_id,))

        if not results:
            raise EntityNotFoundError(self.entity_name, product_id)

        return self._format_entity_data(results[0], self.field_mapping)

    def update(self, product_id, product_name, supplier_id=None, category_id=None, unit=None, price=None):
        """
        Actualiza un producto existente

        Args:
            product_id (int): ID del producto
            product_name (str): Nombre del producto
            supplier_id (int): ID del proveedor (opcional)
            category_id (int): ID de la categoría (opcional)
            unit (str): Unidad de medida (opcional)
            price (float): Precio del producto (opcional)

        Returns:
            bool: True si se actualizó correctamente
        """
        # Validar ID
        validated_id = Validator.validate_integer(
            str(product_id), "ID del Producto", allow_empty=False, min_value=1
        )

        # Validar datos
        validated_data = self._validate_product_data(
            product_name, supplier_id, category_id, unit, price
        )

        # Llamar procedimiento almacenado
        parameters = (
            validated_id,
            validated_data['product_name'],
            validated_data['supplier_id'],
            validated_data['category_id'],
            validated_data['unit'],
            validated_data['price']
        )

        self.call_procedure('sp_UpdateProduct', parameters)
        return True

    def delete(self, product_id):
        """
        Elimina un producto

        Args:
            product_id (int): ID del producto

        Returns:
            bool: True si se eliminó correctamente

        Raises:
            EntityInUseError: Si el producto está siendo usado
        """
        # Validar ID
        validated_id = Validator.validate_integer(
            str(product_id), "ID del Producto", allow_empty=False, min_value=1
        )

        # Verificar si está en uso (el procedimiento maneja esto)
        try:
            self.call_procedure('sp_DeleteProduct', (validated_id,))
            return True
        except Exception as e:
            error_msg = str(e).lower()
            if "tiene órdenes asociadas" in error_msg or "orders" in error_msg:
                raise EntityInUseError(self.entity_name, product_id, "órdenes")
            raise

    def get_all(self):
        """
        Obtiene todos los productos

        Returns:
            list: Lista de diccionarios con datos de productos
        """
        results = self.call_procedure('sp_GetAllProducts')
        return [self._format_entity_data(row, self.field_mapping) for row in results]

    def search(self, search_term):
        """
        Busca productos por nombre

        Args:
            search_term (str): Término de búsqueda

        Returns:
            list: Lista de productos que coinciden
        """
        if not search_term or not search_term.strip():
            return []

        # El procedimiento sp_SearchProducts incluye información adicional
        extended_mapping = [
            'ProductID', 'ProductName', 'SupplierName',
            'CategoryName', 'Unit', 'Price'
        ]

        results = self.call_procedure('sp_SearchProducts', (search_term.strip(),))
        return [self._format_entity_data(row, extended_mapping) for row in results]

    def get_by_category(self, category_id):
        """
        Obtiene productos por categoría

        Args:
            category_id (int): ID de la categoría

        Returns:
            list: Lista de productos de la categoría
        """
        validated_id = Validator.validate_integer(
            str(category_id), "ID de Categoría", allow_empty=False, min_value=1
        )

        query = "SELECT ProductID, ProductName, SupplierID, CategoryID, Unit, Price FROM Products WHERE CategoryID = %s ORDER BY ProductName"
        results = self.db.execute_query(query, (validated_id,))
        return [self._format_entity_data(row, self.field_mapping) for row in results]

    def get_by_supplier(self, supplier_id):
        """
        Obtiene productos por proveedor

        Args:
            supplier_id (int): ID del proveedor

        Returns:
            list: Lista de productos del proveedor
        """
        validated_id = Validator.validate_integer(
            str(supplier_id), "ID de Proveedor", allow_empty=False, min_value=1
        )

        query = "SELECT ProductID, ProductName, SupplierID, CategoryID, Unit, Price FROM Products WHERE SupplierID = %s ORDER BY ProductName"
        results = self.db.execute_query(query, (validated_id,))
        return [self._format_entity_data(row, self.field_mapping) for row in results]

    def get_low_stock_products(self, threshold=10):
        """
        Obtiene productos con stock bajo (si hubiera campo de stock)
        Por ahora retorna productos con precio bajo como ejemplo

        Args:
            threshold (float): Precio umbral

        Returns:
            list: Lista de productos con precio bajo
        """
        query = "SELECT ProductID, ProductName, SupplierID, CategoryID, Unit, Price FROM Products WHERE Price < %s ORDER BY Price"
        results = self.db.execute_query(query, (threshold,))
        return [self._format_entity_data(row, self.field_mapping) for row in results]

    def _validate_product_data(self, product_name, supplier_id, category_id, unit, price):
        """
        Valida los datos de un producto

        Args:
            product_name (str): Nombre del producto
            supplier_id (int): ID del proveedor
            category_id (int): ID de la categoría
            unit (str): Unidad
            price (float): Precio

        Returns:
            dict: Datos validados
        """
        validated_data = {}

        # Validar nombre del producto (requerido)
        validated_data['product_name'] = Validator.validate_string_length(
            product_name, "Nombre del Producto", min_length=1, max_length=50, allow_empty=False
        )

        # Validar supplier_id (opcional)
        validated_data['supplier_id'] = Validator.validate_integer(
            str(supplier_id) if supplier_id is not None else "",
            "ID del Proveedor", allow_empty=True, min_value=1
        )

        # Validar category_id (opcional)
        validated_data['category_id'] = Validator.validate_integer(
            str(category_id) if category_id is not None else "",
            "ID de Categoría", allow_empty=True, min_value=1
        )

        # Validar unit (opcional)
        validated_data['unit'] = Validator.validate_string_length(
            unit if unit is not None else "",
            "Unidad", max_length=25, allow_empty=True
        )

        # Validar price (opcional, pero si se proporciona debe ser positivo)
        validated_data['price'] = Validator.validate_price(
            str(price) if price is not None else "",
            "Precio", allow_empty=True
        )

        return validated_data