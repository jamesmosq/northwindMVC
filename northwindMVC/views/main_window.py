"""
Ventana principal de la aplicación Northwind
"""
import tkinter as tk
from tkinter import ttk
from views.product_view import ProductView
from views.customer_view import CustomerView
from views.employee_view import EmployeeView
from controllers.product_controller import ProductController
from controllers.customer_controller import CustomerController
from controllers.employee_controller import EmployeeController
from models.product import Product
from models.customer import Customer
from models.employee import Employee
from utils.helpers import UIHelpers


class MainWindow:
    """Ventana principal con pestañas para cada entidad"""

    def __init__(self, root, db_connection):
        """
        Inicializa la ventana principal

        Args:
            root: Ventana raíz de Tkinter
            db_connection: Conexión a la base de datos
        """
        self.root = root
        self.db = db_connection

        # Configurar ventana principal
        self._setup_main_window()

        # Crear modelos
        self._create_models()

        # Crear controladores
        self._create_controllers()

        # Crear interfaz
        self._create_interface()

        # Cargar datos iniciales
        self._load_initial_data()

    def _setup_main_window(self):
        """Configura la ventana principal"""
        # Configuración básica de la ventana
        self.root.title("Sistema Northwind - Gestión de Datos")
        self.root.geometry('1400x800')
        self.root.state('zoomed')  # Maximizar en Windows, usar 'zoomed' para Linux/Mac

        # Centrar ventana
        UIHelpers.center_window(self.root, 1400, 800)

        # Configurar ícono si existe
        try:
            self.root.iconbitmap("assets/icons/app_icon.ico")
        except:
            pass  # Si no existe el ícono, continuar sin él

        # Configurar protocolo de cierre
        self.root.protocol("WM_DELETE_WINDOW", self._on_closing)

        # Configurar estilo
        self._setup_styles()

    def _setup_styles(self):
        """Configura estilos personalizados para la aplicación"""
        style = ttk.Style()

        # Configurar tema
        try:
            style.theme_use('clam')  # Tema moderno
        except:
            pass  # Si no está disponible, usar el tema por defecto

        # Personalizar estilos del Notebook
        style.configure('TNotebook', background='#f0f0f0')
        style.configure('TNotebook.Tab', padding=[20, 10])

        # Personalizar Treeview
        style.configure("Treeview.Heading", font=("Arial", 10, "bold"))
        style.configure("Treeview", font=("Arial", 9))

    def _create_models(self):
        """Crea las instancias de los modelos"""
        self.product_model = Product(self.db)
        self.customer_model = Customer(self.db)
        self.employee_model = Employee(self.db)

    def _create_controllers(self):
        """Crea las instancias de los controladores"""
        self.product_controller = ProductController(self.product_model)
        self.customer_controller = CustomerController(self.customer_model)
        self.employee_controller = EmployeeController(self.employee_model)

    def _create_interface(self):
        """Crea la interfaz de usuario principal"""
        # Frame principal
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill="both", expand=True)

        # Título de la aplicación
        title_frame = tk.Frame(main_frame, bg='#2c3e50', height=60)
        title_frame.pack(fill="x", padx=0, pady=0)
        title_frame.pack_propagate(False)

        title_label = tk.Label(
            title_frame,
            text="Sistema de Gestión Northwind",
            font=("Arial", 18, "bold"),
            fg="white",
            bg='#2c3e50'
        )
        title_label.pack(expand=True)

        # Subtítulo con información de conexión
        subtitle_frame = tk.Frame(main_frame, bg='#34495e', height=30)
        subtitle_frame.pack(fill="x", padx=0, pady=0)
        subtitle_frame.pack_propagate(False)

        connection_status = "Conectado" if self.db.is_connected() else "Desconectado"
        subtitle_label = tk.Label(
            subtitle_frame,
            text=f"Base de Datos: {connection_status} | Usuario: root | DB: Northwindx",
            font=("Arial", 10),
            fg="white",
            bg='#34495e'
        )
        subtitle_label.pack(expand=True)

        # Crear el widget Notebook (pestañas)
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(expand=True, fill="both", padx=10, pady=10)

        # Crear pestañas
        self._create_tabs()

        # Barra de estado
        self._create_status_bar(main_frame)

    def _create_tabs(self):
        """Crea las pestañas y sus contenidos"""
        # Pestaña de Productos
        self.products_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.products_frame, text="📦 Productos")
        self.product_view = ProductView(self.products_frame, self.product_controller)

        # Pestaña de Clientes
        self.customers_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.customers_frame, text="👥 Clientes")
        self.customer_view = CustomerView(self.customers_frame, self.customer_controller)

        # Pestaña de Empleados
        self.employees_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.employees_frame, text="👤 Empleados")
        self.employee_view = EmployeeView(self.employees_frame, self.employee_controller)

        # Configurar evento de cambio de pestaña
        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)

    def _create_status_bar(self, parent):
        """Crea la barra de estado"""
        self.status_bar = tk.Frame(parent, bg='#ecf0f1', height=25)
        self.status_bar.pack(fill="x", side="bottom")
        self.status_bar.pack_propagate(False)

        # Etiqueta de estado
        self.status_label = tk.Label(
            self.status_bar,
            text="Listo",
            font=("Arial", 9),
            bg='#ecf0f1',
            fg='#2c3e50',
            anchor="w"
        )
        self.status_label.pack(side="left", padx=10, pady=2)

        # Información adicional en la derecha
        self.info_label = tk.Label(
            self.status_bar,
            text="Sistema MVC | Versión 1.0",
            font=("Arial", 9),
            bg='#ecf0f1',
            fg='#7f8c8d',
            anchor="e"
        )
        self.info_label.pack(side="right", padx=10, pady=2)

    def _load_initial_data(self):
        """Carga los datos iniciales en todas las pestañas"""
        try:
            # Mostrar mensaje de carga
            self.update_status("Cargando datos iniciales...")

            # Cargar datos después de un pequeño delay para que se muestre el mensaje
            self.root.after(100, self._do_initial_load)

        except Exception as e:
            UIHelpers.show_error_message("Error", f"Error cargando datos iniciales: {str(e)}")
            self.update_status("Error cargando datos")

    def _do_initial_load(self):
        """Ejecuta la carga inicial de datos"""
        try:
            # Cargar productos
            self.product_view._refresh_list()

            # Cargar clientes
            self.customer_view._refresh_list()

            # Cargar empleados
            self.employee_view._refresh_list()

            self.update_status("Datos cargados correctamente")

            # Enfocar la primera pestaña
            self.notebook.select(0)

        except Exception as e:
            UIHelpers.show_error_message("Error", f"Error en carga inicial: {str(e)}")
            self.update_status("Error en carga inicial")

    def _on_tab_changed(self, event):
        """Maneja el cambio de pestañas"""
        selected_tab = self.notebook.index(self.notebook.select())
        tab_names = ["Productos", "Clientes", "Empleados"]

        if selected_tab < len(tab_names):
            self.update_status(f"Gestión de {tab_names[selected_tab]}")

    def update_status(self, message):
        """
        Actualiza el mensaje de la barra de estado

        Args:
            message (str): Mensaje a mostrar
        """
        self.status_label.config(text=message)
        self.root.update_idletasks()

    def _on_closing(self):
        """Maneja el cierre de la aplicación"""
        try:
            # Confirmar cierre si hay cambios pendientes
            if UIHelpers.show_confirmation_dialog(
                    "Confirmar Salida",
                    "¿Está seguro que desea salir de la aplicación?"
            ):
                self.update_status("Cerrando aplicación...")

                # Cerrar conexión a base de datos
                if self.db:
                    self.db.disconnect()

                # Cerrar ventana
                self.root.destroy()
        except Exception as e:
            print(f"Error al cerrar aplicación: {e}")
            self.root.destroy()

    def show_about_dialog(self):
        """Muestra el diálogo Acerca de"""
        about_text = """
Sistema de Gestión Northwind
Versión 1.0

Desarrollado con:
- Python 3.x
- Tkinter (GUI)
- MySQL (Base de Datos)
- Patrón MVC

Características:
✓ Gestión de Productos
✓ Gestión de Clientes  
✓ Gestión de Empleados
✓ Manejo de Imágenes
✓ Validación de Datos
✓ Interfaz Intuitiva

Copyright © 2024
        """

        # Crear ventana de diálogo personalizada
        about_window = tk.Toplevel(self.root)
        about_window.title("Acerca de Northwind")
        about_window.geometry("400x350")
        about_window.resizable(False, False)
        about_window.transient(self.root)
        about_window.grab_set()

        # Centrar ventana
        UIHelpers.center_window(about_window, 400, 350)

        # Contenido
        tk.Label(
            about_window,
            text=about_text,
            font=("Arial", 10),
            justify="left",
            padx=20,
            pady=20
        ).pack(expand=True, fill="both")

        # Botón cerrar
        tk.Button(
            about_window,
            text="Cerrar",
            command=about_window.destroy,
            font=("Arial", 10),
            bg="#3498db",
            fg="white",
            width=10
        ).pack(pady=10)

    def refresh_all_data(self):
        """Actualiza los datos de todas las pestañas"""
        try:
            self.update_status("Actualizando datos...")

            # Refrescar todas las vistas
            self.product_view._refresh_list()
            self.customer_view._refresh_list()
            self.employee_view._refresh_list()

            self.update_status("Datos actualizados correctamente")

        except Exception as e:
            UIHelpers.show_error_message("Error", f"Error actualizando datos: {str(e)}")
            self.update_status("Error actualizando datos")

    def get_current_view(self):
        """
        Obtiene la vista actualmente seleccionada

        Returns:
            BaseView: Vista activa
        """
        selected_tab = self.notebook.index(self.notebook.select())

        if selected_tab == 0:
            return self.product_view
        elif selected_tab == 1:
            return self.customer_view
        elif selected_tab == 2:
            return self.employee_view

        return None

    def switch_to_tab(self, tab_index):
        """
        Cambia a una pestaña específica

        Args:
            tab_index (int): Índice de la pestaña (0=Productos, 1=Clientes, 2=Empleados)
        """
        if 0 <= tab_index < self.notebook.index("end"):
            self.notebook.select(tab_index)