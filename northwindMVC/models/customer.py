"""
Modelo para la entidad Customer
"""
from models.base_model import BaseModel
from utils.exceptions import EntityNotFoundError, EntityInUseError, DatabaseOperationError
from utils.validators import Validator


class Customer(BaseModel):
    """Modelo para gestionar clientes"""

    def __init__(self, db_connection):
        super().__init__(db_connection)
        self.table_name = "Customers"
        self.entity_name = "Cliente"
        self.field_mapping = [
            'CustomerID', 'CustomerName', 'ContactName',
            'Address', 'City', 'PostalCode', 'Country'
        ]

    def create(self, customer_name, contact_name=None, address=None,
               city=None, postal_code=None, country=None):
        """
        Crea un nuevo cliente

        Args:
            customer_name (str): Nombre del cliente (requerido)
            contact_name (str): Nombre del contacto (opcional)
            address (str): Dirección (opcional)
            city (str): Ciudad (opcional)
            postal_code (str): Código postal (opcional)
            country (str): País (opcional)

        Returns:
            int: ID del cliente creado
        """
        # Validaciones
        validated_data = self._validate_customer_data(
            customer_name, contact_name, address, city, postal_code, country
        )

        # Llamar procedimiento almacenado
        parameters = (
            validated_data['customer_name'],
            validated_data['contact_name'],
            validated_data['address'],
            validated_data['city'],
            validated_data['postal_code'],
            validated_data['country']
        )

        results = self.call_procedure('sp_InsertCustomer', parameters)

        if results and len(results) > 0:
            return results[0][0]  # ID del cliente creado

        raise DatabaseOperationError("No se pudo obtener el ID del cliente creado")

    def get_by_id(self, customer_id):
        """
        Obtiene un cliente por su ID

        Args:
            customer_id (int): ID del cliente

        Returns:
            dict: Datos del cliente
        """
        validated_id = Validator.validate_integer(
            str(customer_id), "ID del Cliente", allow_empty=False, min_value=1
        )

        results = self.call_procedure('sp_GetCustomer', (validated_id,))

        if not results:
            raise EntityNotFoundError(self.entity_name, customer_id)

        return self._format_entity_data(results[0], self.field_mapping)

    def update(self, customer_id, customer_name, contact_name=None, address=None,
               city=None, postal_code=None, country=None):
        """
        Actualiza un cliente existente

        Args:
            customer_id (int): ID del cliente
            customer_name (str): Nombre del cliente
            contact_name (str): Nombre del contacto (opcional)
            address (str): Dirección (opcional)
            city (str): Ciudad (opcional)
            postal_code (str): Código postal (opcional)
            country (str): País (opcional)

        Returns:
            bool: True si se actualizó correctamente
        """
        # Validar ID
        validated_id = Validator.validate_integer(
            str(customer_id), "ID del Cliente", allow_empty=False, min_value=1
        )

        # Validar datos
        validated_data = self._validate_customer_data(
            customer_name, contact_name, address, city, postal_code, country
        )

        # Llamar procedimiento almacenado
        parameters = (
            validated_id,
            validated_data['customer_name'],
            validated_data['contact_name'],
            validated_data['address'],
            validated_data['city'],
            validated_data['postal_code'],
            validated_data['country']
        )

        self.call_procedure('sp_UpdateCustomer', parameters)
        return True

    def delete(self, customer_id):
        """
        Elimina un cliente

        Args:
            customer_id (int): ID del cliente

        Returns:
            bool: True si se eliminó correctamente
        """
        validated_id = Validator.validate_integer(
            str(customer_id), "ID del Cliente", allow_empty=False, min_value=1
        )

        try:
            self.call_procedure('sp_DeleteCustomer', (validated_id,))
            return True
        except Exception as e:
            error_msg = str(e).lower()
            if "tiene órdenes asociadas" in error_msg or "orders" in error_msg:
                raise EntityInUseError(self.entity_name, customer_id, "órdenes")
            raise

    def get_all(self):
        """
        Obtiene todos los clientes

        Returns:
            list: Lista de diccionarios con datos de clientes
        """
        results = self.call_procedure('sp_GetAllCustomers')
        return [self._format_entity_data(row, self.field_mapping) for row in results]

    def search(self, search_term):
        """
        Busca clientes por nombre o contacto

        Args:
            search_term (str): Término de búsqueda

        Returns:
            list: Lista de clientes que coinciden
        """
        if not search_term or not search_term.strip():
            return []

        results = self.call_procedure('sp_SearchCustomers', (search_term.strip(),))
        return [self._format_entity_data(row, self.field_mapping) for row in results]

    def get_by_country(self, country):
        """
        Obtiene clientes por país

        Args:
            country (str): País

        Returns:
            list: Lista de clientes del país
        """
        if not country or not country.strip():
            return []

        query = "SELECT CustomerID, CustomerName, ContactName, Address, City, PostalCode, Country FROM Customers WHERE Country = %s ORDER BY CustomerName"
        results = self.db.execute_query(query, (country.strip(),))
        return [self._format_entity_data(row, self.field_mapping) for row in results]

    def get_by_city(self, city):
        """
        Obtiene clientes por ciudad

        Args:
            city (str): Ciudad

        Returns:
            list: Lista de clientes de la ciudad
        """
        if not city or not city.strip():
            return []

        query = "SELECT CustomerID, CustomerName, ContactName, Address, City, PostalCode, Country FROM Customers WHERE City = %s ORDER BY CustomerName"
        results = self.db.execute_query(query, (city.strip(),))
        return [self._format_entity_data(row, self.field_mapping) for row in results]

    def get_countries(self):
        """
        Obtiene lista de países únicos

        Returns:
            list: Lista de países
        """
        query = "SELECT DISTINCT Country FROM Customers WHERE Country IS NOT NULL ORDER BY Country"
        results = self.db.execute_query(query)
        return [row[0] for row in results if row[0]]

    def get_cities(self, country=None):
        """
        Obtiene lista de ciudades únicas, opcionalmente filtradas por país

        Args:
            country (str): País para filtrar (opcional)

        Returns:
            list: Lista de ciudades
        """
        if country:
            query = "SELECT DISTINCT City FROM Customers WHERE Country = %s AND City IS NOT NULL ORDER BY City"
            results = self.db.execute_query(query, (country,))
        else:
            query = "SELECT DISTINCT City FROM Customers WHERE City IS NOT NULL ORDER BY City"
            results = self.db.execute_query(query)

        return [row[0] for row in results if row[0]]

    def _validate_customer_data(self, customer_name, contact_name, address,
                                city, postal_code, country):
        """
        Valida los datos de un cliente

        Args:
            customer_name (str): Nombre del cliente
            contact_name (str): Nombre del contacto
            address (str): Dirección
            city (str): Ciudad
            postal_code (str): Código postal
            country (str): País

        Returns:
            dict: Datos validados
        """
        validated_data = {}

        # Validar nombre del cliente (requerido)
        validated_data['customer_name'] = Validator.validate_string_length(
            customer_name, "Nombre del Cliente", min_length=1, max_length=50, allow_empty=False
        )

        # Validar nombre del contacto (opcional)
        validated_data['contact_name'] = Validator.validate_string_length(
            contact_name if contact_name is not None else "",
            "Nombre del Contacto", max_length=50, allow_empty=True
        )

        # Validar dirección (opcional)
        validated_data['address'] = Validator.validate_string_length(
            address if address is not None else "",
            "Dirección", max_length=50, allow_empty=True
        )

        # Validar ciudad (opcional)
        validated_data['city'] = Validator.validate_string_length(
            city if city is not None else "",
            "Ciudad", max_length=20, allow_empty=True
        )

        # Validar código postal (opcional)
        validated_data['postal_code'] = Validator.validate_string_length(
            postal_code if postal_code is not None else "",
            "Código Postal", max_length=10, allow_empty=True
        )

        # Validar país (opcional)
        validated_data['country'] = Validator.validate_string_length(
            country if country is not None else "",
            "País", max_length=15, allow_empty=True
        )

        return validated_data