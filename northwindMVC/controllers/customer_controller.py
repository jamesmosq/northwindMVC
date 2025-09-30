"""
Controlador para la gestión de clientes
"""
from abc import ABC

from controllers.base_controller import BaseController
from utils.exceptions import DatabaseOperationError
from utils.validators import Validator
from utils.helpers import safe_str, DataFormatter


class CustomerController(BaseController, ABC):
    """Controlador específico para clientes"""

    def __init__(self, customer_model):
        super().__init__(customer_model)
        self.required_fields = ['customer_name']
        self.string_fields = ['customer_name', 'contact_name', 'address', 'city', 'postal_code', 'country']

    def create(self, customer_name=None, contact_name=None, address=None,
               city=None, postal_code=None, country=None):
        """
        Crea un nuevo cliente

        Args:
            customer_name (str): Nombre del cliente
            contact_name (str): Nombre del contacto
            address (str): Dirección
            city (str): Ciudad
            postal_code (str): Código postal
            country (str): País

        Returns:
            int: ID del cliente creado
        """
        data = {
            'customer_name': customer_name,
            'contact_name': contact_name,
            'address': address,
            'city': city,
            'postal_code': postal_code,
            'country': country
        }
        return super().create(**data)

    def update(self, customer_id, customer_name=None, contact_name=None,
               address=None, city=None, postal_code=None, country=None):
        """
        Actualiza un cliente existente

        Args:
            customer_id (int): ID del cliente
            customer_name (str): Nombre del cliente
            contact_name (str): Nombre del contacto
            address (str): Dirección
            city (str): Ciudad
            postal_code (str): Código postal
            country (str): País

        Returns:
            bool: True si se actualizó correctamente
        """
        data = {
            'customer_name': customer_name,
            'contact_name': contact_name,
            'address': address,
            'city': city,
            'postal_code': postal_code,
            'country': country
        }
        return super().update(customer_id, **data)

    def _preprocess_create_data(self, **kwargs):
        """Pre-procesa los datos antes de crear un cliente"""
        return self._validate_and_clean_customer_data(**kwargs)

    def _preprocess_update_data(self, entity_id, **kwargs):
        """Pre-procesa los datos antes de actualizar un cliente"""
        return self._validate_and_clean_customer_data(**kwargs)

    def _validate_and_clean_customer_data(self, **kwargs):
        """
        Valida y limpia los datos del cliente

        Returns:
            dict: Datos validados y limpiados
        """
        cleaned_data = {}

        # Validar nombre del cliente (requerido)
        customer_name = kwargs.get('customer_name', '')
        if isinstance(customer_name, str):
            customer_name = customer_name.strip()

        cleaned_data['customer_name'] = Validator.validate_string_length(
            safe_str(customer_name), "Nombre del Cliente",
            min_length=1, max_length=50, allow_empty=False
        )

        # Capitalizar nombre del cliente
        cleaned_data['customer_name'] = DataFormatter.capitalize_name(cleaned_data['customer_name'])

        # Validar nombre del contacto (opcional)
        contact_name = kwargs.get('contact_name', '')
        cleaned_data['contact_name'] = Validator.validate_string_length(
            safe_str(contact_name), "Nombre del Contacto",
            max_length=50, allow_empty=True
        )

        if cleaned_data['contact_name']:
            cleaned_data['contact_name'] = DataFormatter.capitalize_name(cleaned_data['contact_name'])

        # Validar dirección (opcional)
        address = kwargs.get('address', '')
        cleaned_data['address'] = Validator.validate_string_length(
            safe_str(address), "Dirección",
            max_length=50, allow_empty=True
        )

        # Validar ciudad (opcional)
        city = kwargs.get('city', '')
        cleaned_data['city'] = Validator.validate_string_length(
            safe_str(city), "Ciudad",
            max_length=20, allow_empty=True
        )

        if cleaned_data['city']:
            cleaned_data['city'] = DataFormatter.capitalize_name(cleaned_data['city'])

        # Validar código postal (opcional)
        postal_code = kwargs.get('postal_code', '')
        if postal_code:
            cleaned_data['postal_code'] = DataFormatter.format_postal_code(
                safe_str(postal_code), cleaned_data.get('country')
            )
            # Validar longitud después del formateo
            cleaned_data['postal_code'] = Validator.validate_string_length(
                cleaned_data['postal_code'], "Código Postal",
                max_length=10, allow_empty=True
            )
        else:
            cleaned_data['postal_code'] = None

        # Validar país (opcional)
        country = kwargs.get('country', '')
        cleaned_data['country'] = Validator.validate_string_length(
            safe_str(country), "País",
            max_length=15, allow_empty=True
        )

        if cleaned_data['country']:
            cleaned_data['country'] = DataFormatter.capitalize_name(cleaned_data['country'])

        return cleaned_data

    def _postprocess_get_data(self, entity_data):
        """Post-procesa los datos obtenidos de un cliente"""
        if not entity_data:
            return entity_data

        # Asegurar que los campos tengan valores por defecto
        entity_data['CustomerName'] = entity_data.get('CustomerName', '')
        entity_data['ContactName'] = entity_data.get('ContactName', '')
        entity_data['Address'] = entity_data.get('Address', '')
        entity_data['City'] = entity_data.get('City', '')
        entity_data['PostalCode'] = entity_data.get('PostalCode', '')
        entity_data['Country'] = entity_data.get('Country', '')

        # Crear campo de dirección completa
        address_parts = []
        if entity_data['Address']:
            address_parts.append(entity_data['Address'])
        if entity_data['City']:
            address_parts.append(entity_data['City'])
        if entity_data['PostalCode']:
            address_parts.append(entity_data['PostalCode'])
        if entity_data['Country']:
            address_parts.append(entity_data['Country'])

        entity_data['FullAddress'] = ', '.join(address_parts)

        return entity_data

    def get_by_country(self, country):
        """
        Obtiene clientes por país

        Args:
            country (str): País

        Returns:
            list: Lista de clientes del país
        """
        try:
            if not country or not country.strip():
                return []

            # Validar y formatear país
            formatted_country = DataFormatter.capitalize_name(country.strip())

            customers = self.model.get_by_country(formatted_country)

            # Post-procesar cada cliente
            processed_customers = []
            for customer in customers:
                processed_customer = self._postprocess_get_data(customer)
                processed_customers.append(processed_customer)

            return processed_customers

        except Exception as e:
            raise DatabaseOperationError(f"Error obteniendo clientes por país: {str(e)}")

    def get_by_city(self, city):
        """
        Obtiene clientes por ciudad

        Args:
            city (str): Ciudad

        Returns:
            list: Lista de clientes de la ciudad
        """
        try:
            if not city or not city.strip():
                return []

            # Validar y formatear ciudad
            formatted_city = DataFormatter.capitalize_name(city.strip())

            customers = self.model.get_by_city(formatted_city)

            # Post-procesar cada cliente
            processed_customers = []
            for customer in customers:
                processed_customer = self._postprocess_get_data(customer)
                processed_customers.append(processed_customer)

            return processed_customers

        except Exception as e:
            raise DatabaseOperationError(f"Error obteniendo clientes por ciudad: {str(e)}")

    def get_countries(self):
        """
        Obtiene lista de países únicos

        Returns:
            list: Lista de países
        """
        try:
            return self.model.get_countries()
        except Exception as e:
            raise DatabaseOperationError(f"Error obteniendo países: {str(e)}")

    def get_cities(self, country=None):
        """
        Obtiene lista de ciudades únicas

        Args:
            country (str): País para filtrar (opcional)

        Returns:
            list: Lista de ciudades
        """
        try:
            if country:
                formatted_country = DataFormatter.capitalize_name(country.strip())
                return self.model.get_cities(formatted_country)
            else:
                return self.model.get_cities()
        except Exception as e:
            raise DatabaseOperationError(f"Error obteniendo ciudades: {str(e)}")

    def validate_customer_data_for_ui(self, form_data):
        """
        Valida datos de cliente desde la UI sin guardar

        Args:
            form_data (dict): Datos del formulario

        Returns:
            tuple: (is_valid, errors_dict)
        """
        errors = {}

        try:
            self._validate_and_clean_customer_data(**form_data)
        except Exception as e:
            error_msg = str(e)

            if "Nombre del Cliente" in error_msg:
                errors['customer_name'] = error_msg
            elif "Nombre del Contacto" in error_msg:
                errors['contact_name'] = error_msg
            elif "Dirección" in error_msg:
                errors['address'] = error_msg
            elif "Ciudad" in error_msg:
                errors['city'] = error_msg
            elif "Código Postal" in error_msg:
                errors['postal_code'] = error_msg
            elif "País" in error_msg:
                errors['country'] = error_msg
            else:
                errors['general'] = error_msg

        return len(errors) == 0, errors

    def get_customer_summary(self, customer_id):
        """
        Obtiene un resumen del cliente con información adicional

        Args:
            customer_id (int): ID del cliente

        Returns:
            dict: Resumen del cliente
        """
        try:
            customer = self.get_by_id(customer_id)

            # Agregar información adicional al resumen
            summary = customer.copy()
            summary['HasContact'] = bool(customer.get('ContactName'))
            summary['HasAddress'] = bool(customer.get('Address'))
            summary['HasCity'] = bool(customer.get('City'))
            summary['HasCountry'] = bool(customer.get('Country'))
            summary['IsComplete'] = all([
                customer.get('CustomerName'),
                customer.get('ContactName'),
                customer.get('Address'),
                customer.get('City'),
                customer.get('Country')
            ])

            return summary

        except Exception as e:
            raise DatabaseOperationError(f"Error obteniendo resumen del cliente: {str(e)}")
