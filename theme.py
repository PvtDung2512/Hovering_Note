def get_light_theme():
    return """
    QWidget {
        background-color: #f5f6f8;
        color: #1f1f1f;
        font-size: 13px;
    }

    QLabel#titleLabel {
        font-size: 24px;
        font-weight: 700;
        color: #111;
    }

    QListWidget {
    background-color: #ffffff;
    border: 1px solid #dcdfe5;
    border-radius: 10px;
    padding: 6px;
    outline: none;
    }

    QListWidget::item {
        padding: 10px;
        border-radius: 8px;
        margin: 2px 0px;
    }

    QListWidget::item:selected {
        background-color: #e9eefb;
        color: #111111;
        border: 1px solid #c7d2f0;
    }

    QLineEdit, QTextEdit {
        background-color: #ffffff;
        border: 1px solid #d0d5dd;
        border-radius: 8px;
        padding: 8px;
        color: #111;
    }

    QPushButton {
        background-color: #ffffff;
        border: 1px solid #cfd4dc;
        border-radius: 8px;
        padding: 8px 12px;
    }

    QPushButton:hover {
        background-color: #f0f2f5;
    }
    """


def get_dark_theme():
    return """
    QWidget {
        background-color: #17181b;
        color: #f4f4f4;
        font-size: 13px;
    }

    QLabel#titleLabel {
        font-size: 24px;
        font-weight: 700;
        color: #ffffff;
    }

    QListWidget {
        background-color: #202329;
        border: 1px solid #343942;
        border-radius: 10px;
        padding: 6px;
    }

    QListWidget::item:selected {
        background-color: #313844;
    }

    QLineEdit, QTextEdit {
        background-color: #2a2d33;
        border: 1px solid #3a3f47;
        border-radius: 8px;
        padding: 8px;
        color: #ffffff;
    }

    QPushButton {
        background-color: #343942;
        border: 1px solid #4b5260;
        border-radius: 8px;
        padding: 8px 12px;
    }

    QPushButton:hover {
        background-color: #404754;
    }
    """