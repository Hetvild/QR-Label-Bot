import io
import os
import tempfile
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import List, Dict, Any, Optional

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from utils.generate_code import generate_qr_code


@dataclass
class PDFConfig:
    """Конфигурация для генерации PDF."""

    page_width: float
    page_height: float
    margin: float
    qr_size: float
    qr_image_size: float
    font_name: str
    font_size: int

    @classmethod
    def default(cls) -> "PDFConfig":
        """Создает конфигурацию по умолчанию."""
        page_width, page_height = A4
        return cls(
            page_width=page_width,
            page_height=page_height,
            margin=5 * mm,
            qr_size=50 * mm,
            qr_image_size=30 * mm,
            font_name="DejaVuSans",
            font_size=9,
        )


@dataclass
class QRPosition:
    """Позиция QR-кода на странице."""

    x: float
    y: float
    text_x: float


class PDFQRGenerator:
    """Генератор PDF с QR-кодами."""

    def __init__(self, config: Optional[PDFConfig] = None):
        self.config = config or PDFConfig.default()
        self._setup_font()

    def _setup_font(self) -> None:
        """Настройка шрифта для PDF."""
        font_path = self._get_font_path()
        if not font_path.exists():
            raise FileNotFoundError(f"Файл шрифта не найден: {font_path}")

        pdfmetrics.registerFont(
            TTFont(name=self.config.font_name, filename=str(font_path))
        )

    def _get_font_path(self) -> Path:
        """Получение пути к файлу шрифта."""
        base_dir = Path(__file__).parent
        return base_dir / "fonts" / "DejaVuSans.ttf"

    def _calculate_layout(self) -> tuple[int, int]:
        """Вычисление количества строк и колонок на странице."""
        available_width = self.config.page_width - 2 * self.config.margin
        available_height = self.config.page_height - 2 * self.config.margin

        qr_per_row = 4  # фиксированное количество QR на строку
        qr_per_col = int(available_height // self.config.qr_size)

        return qr_per_row, qr_per_col

    def _calculate_qr_position(self, row: int, col: int) -> QRPosition:
        """Вычисление позиции QR-кода по строке и колонке."""
        x = self.config.margin + col * self.config.qr_size
        y = (
            self.config.page_height
            - self.config.margin
            - (row + 1) * self.config.qr_size
            + 10 * mm
        )
        text_x = x + self.config.qr_size / 2

        return QRPosition(x=x, y=y, text_x=text_x)

    @contextmanager
    def _temporary_qr_file(self, barcode: str):
        """Контекстный менеджер для работы с временными файлами QR-кодов."""
        img = generate_qr_code(barcode)

        with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmpfile:
            img.save(tmpfile.name)
            temp_filename = tmpfile.name

        try:
            yield temp_filename
        finally:
            if os.path.exists(temp_filename):
                os.remove(temp_filename)

    def _draw_qr_code(
        self, pdf: canvas.Canvas, temp_filename: str, position: QRPosition
    ) -> None:
        """Отрисовка QR-кода на PDF."""
        pdf.drawImage(
            temp_filename,
            position.x + (self.config.qr_size - self.config.qr_image_size) / 2,
            position.y,
            width=self.config.qr_image_size,
            height=self.config.qr_image_size,
        )

    def _draw_labels(
        self, pdf: canvas.Canvas, data: Dict[str, Any], position: QRPosition
    ) -> None:
        """Отрисовка подписей под QR-кодом."""
        labels = [
            f"VIN: {data.get('vin', 'N/A')}",
            f"Model: {data.get('model', 'N/A')}",
            f"Color: {data.get('color', 'N/A')}",
        ]

        for i, label in enumerate(labels):
            y_offset = position.y - (5 + i * 5) * mm
            pdf.drawCentredString(position.text_x, y_offset, label)

    def create_pdf(self, data_list: List[Dict[str, Any]]) -> io.BytesIO:
        """
        Создание PDF-файла с QR-кодами и подписями.

        Args:
            data_list: Список словарей с данными для QR-кодов

        Returns:
            BytesIO объект с PDF-данными

        Raises:
            ValueError: Если список данных пуст
            FileNotFoundError: Если файл шрифта не найден
        """
        if not data_list:
            raise ValueError("Список данных не может быть пустым")

        qr_per_row, qr_per_col = self._calculate_layout()

        pdf_buffer = io.BytesIO()
        pdf = canvas.Canvas(pdf_buffer, pagesize=A4)
        pdf.setFont(self.config.font_name, self.config.font_size)

        for i, data in enumerate(data_list):
            row = i % qr_per_col

            if i != 0 and row == 0:
                pdf.showPage()
                pdf.setFont(self.config.font_name, self.config.font_size)

            barcode = data.get("barcode")
            if not barcode:
                continue

            with self._temporary_qr_file(barcode) as temp_filename:
                for col in range(qr_per_row):
                    position = self._calculate_qr_position(row=row, col=col)
                    self._draw_qr_code(pdf, temp_filename, position)
                    self._draw_labels(pdf, data, position)

        pdf.save()
        pdf_buffer.seek(0)

        return pdf_buffer


# Фабричная функция для обратной совместимости
def create_pdf(data_list: List[Dict[str, Any]]) -> io.BytesIO:
    generator = PDFQRGenerator()
    return generator.create_pdf(data_list)


def create_pdf_with_config(
    data_list: List[Dict[str, Any]], qr_size: float = 60 * mm, margin: float = 5 * mm
) -> io.BytesIO:
    config = PDFConfig.default()
    config.qr_size = qr_size
    config.margin = margin

    generator = PDFQRGenerator(config)
    return generator.create_pdf(data_list)
