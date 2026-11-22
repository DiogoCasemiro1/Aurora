"""Cores e folha de estilo (QSS) da interface."""

COR_USUARIO = "#2563eb"
COR_AURORA = "#7c3aed"
COR_ERRO = "#dc2626"

STYLESHEET = """
#sidebar {
    background-color: #1f2430;
}
#sidebar QLabel#logo {
    color: #ffffff;
    font-size: 20px;
    font-weight: bold;
    padding: 8px 4px;
}
#sidebar QPushButton {
    background-color: #7c3aed;
    color: #ffffff;
    border: none;
    border-radius: 6px;
    padding: 8px;
}
#sidebar QPushButton:hover {
    background-color: #6d28d9;
}
#sidebar QListWidget {
    background: transparent;
    border: none;
    color: #e5e7eb;
}
#sidebar QListWidget::item {
    padding: 8px;
    border-radius: 6px;
}
#sidebar QListWidget::item:selected {
    background-color: #374151;
}
QPushButton#enviar {
    background-color: #2563eb;
    color: #ffffff;
    border: none;
    border-radius: 6px;
    padding: 8px 18px;
}
QPushButton#enviar:disabled {
    background-color: #9ca3af;
}
QLabel#status {
    color: #6b7280;
    font-style: italic;
}
"""