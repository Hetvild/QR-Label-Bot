import qrcode


def generate_qr_code(data: str):
    """
    Функция принимает на вход строку и генерирует QR-коды
    :param data:
    :return:
    """
    # Проверяем что data это строка
    if isinstance(data, str):
        qr = qrcode.QRCode(version=1, box_size=10, border=1)
        qr.add_data(data)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        return img
    else:
        raise TypeError(
            "Функция принимает на вход строку, а вы передали: {}".format(type(data))
        )


def generate_datamatrix_code(list_data: list):
    """
    Функция принимает на вход список словарей со штрих-кодами и описанием и генерирует DataMatrix-коды
    :return:
    """
    pass


def generate_bar_code(list_data: list):
    """
    Функция принимает на вход список словарей со штрих-кодами и описанием и генерирует Bar-коды
    :return:
    """
    pass
