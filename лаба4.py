from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QAction, QColorDialog
)
from PyQt5.QtGui import QPainter, QColor, QPen
from PyQt5.QtCore import Qt, QRect, QPoint
import sys



# БАЗОВЫЙ КЛАСС ФИГУРЫ
class Shape:
    def __init__(self, x, y, w, h, color=QColor("black")):
        self.x = x  # Координата X
        self.y = y  # Координата Y
        self.w = w  # Ширина
        self.h = h  # Высота
        self.color = color  # Цвет контура
        self.selected = False  # Выделена ли фигура
        self.pen_width = 4  # Толщина контура

    # Метод отрисовки (переопределяется в наследниках)
    def draw(self, painter: QPainter):
        raise NotImplementedError

    # Проверка, попадает ли точка внутрь фигуры
    def contains(self, point: QPoint):
        return QRect(self.x, self.y, self.w, self.h).contains(point)

    # Перемещение фигуры с контролем границ
    def move(self, dx, dy, area: QRect):
        new_rect = QRect(self.x + dx, self.y + dy, self.w, self.h)
        if area.contains(new_rect):
            self.x += dx
            self.y += dy

    # Изменение размера фигуры с контролем границ
    def resize(self, dw, dh, area: QRect):
        new_rect = QRect(self.x, self.y, self.w + dw, self.h + dh)
        if new_rect.width() > 10 and new_rect.height() > 10 and area.contains(new_rect):
            self.w += dw
            self.h += dh

    # Установка цвета контура
    def set_color(self, color: QColor):
        self.color = color

    # Рисование рамки выделения
    def draw_selection(self, painter: QPainter):
        pen = QPen(Qt.blue)
        pen.setStyle(Qt.DashLine)
        pen.setWidth(2)
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        painter.drawRect(self.x - 4, self.y - 4, self.w + 8, self.h + 8)



# КОНКРЕТНЫЕ ФИГУРЫ (НАСЛЕДНИКИ Shape)
class RectangleShape(Shape):
    def draw(self, painter: QPainter):
        pen = QPen(self.color)
        pen.setWidth(self.pen_width)
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        painter.drawRect(self.x, self.y, self.w, self.h)
        if self.selected:
            self.draw_selection(painter)

class EllipseShape(Shape):
    def draw(self, painter: QPainter):
        pen = QPen(self.color)
        pen.setWidth(self.pen_width)
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        painter.drawEllipse(self.x, self.y, self.w, self.h)
        if self.selected:
            self.draw_selection(painter)

class CircleShape(Shape):
    def draw(self, painter: QPainter):
        size = min(self.w, self.h)
        pen = QPen(self.color)
        pen.setWidth(self.pen_width)
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        painter.drawEllipse(self.x, self.y, size, size)
        if self.selected:
            self.draw_selection(painter)

class LineShape(Shape):
    def draw(self, painter: QPainter):
        pen = QPen(self.color)
        pen.setWidth(self.pen_width)
        pen.setCapStyle(Qt.RoundCap)
        painter.setPen(pen)
        painter.drawLine(self.x, self.y, self.x + self.w, self.y + self.h)
        if self.selected:
            self.draw_selection(painter)

class TriangleShape(Shape):
    def draw(self, painter: QPainter):
        pen = QPen(self.color)
        pen.setWidth(self.pen_width)
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        points = [
            QPoint(self.x + self.w // 2, self.y),
            QPoint(self.x, self.y + self.h),
            QPoint(self.x + self.w, self.y + self.h)
        ]
        painter.drawPolygon(*points)
        if self.selected:
            self.draw_selection(painter)


# СОБСТВЕННЫЙ КОНТЕЙНЕР
class ShapeContainer:
    def __init__(self):
        self.items = []

    def add(self, shape):
        self.items.append(shape)

    def remove(self, shape):
        if shape in self.items:
            self.items.remove(shape)

    def __iter__(self):
        return iter(self.items)


# РАБОЧАЯ ОБЛАСТЬ
class Canvas(QWidget):
    def __init__(self):
        super().__init__()
        self.shapes = ShapeContainer()
        self.setFocusPolicy(Qt.StrongFocus)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        for shape in self.shapes:
            shape.draw(painter)

    # Выделение фигуры мышью
    def mousePressEvent(self, event):
        if event.modifiers() & Qt.ControlModifier:
            for s in self.shapes:
                if s.contains(event.pos()):
                    s.selected = not s.selected
        else:
            for s in self.shapes:
                s.selected = False
            for s in reversed(list(self.shapes)):
                if s.contains(event.pos()):
                    s.selected = True
                    break
        self.update()

    # Управление клавиатурой (движение, удаление, изменение размера)
    def keyPressEvent(self, event):
        area = self.rect()
        move_step = 10 if event.modifiers() & Qt.ShiftModifier else 2
        resize_step = 5

        for s in list(self.shapes):
            if not s.selected:
                continue

            # Удаление
            if event.key() == Qt.Key_Delete:
                self.shapes.remove(s)

            # Перемещение стрелками
            elif event.key() == Qt.Key_Left:
                s.move(-move_step, 0, area)
            elif event.key() == Qt.Key_Right:
                s.move(move_step, 0, area)
            elif event.key() == Qt.Key_Up:
                s.move(0, -move_step, area)
            elif event.key() == Qt.Key_Down:
                s.move(0, move_step, area)

            # Изменение размера (Ctrl + стрелки)
            if event.modifiers() & Qt.ControlModifier:
                if event.key() == Qt.Key_Left:
                    s.resize(-resize_step, 0, area)
                elif event.key() == Qt.Key_Right:
                    s.resize(resize_step, 0, area)
                elif event.key() == Qt.Key_Up:
                    s.resize(0, -resize_step, area)
                elif event.key() == Qt.Key_Down:
                    s.resize(0, resize_step, area)

        self.update()

    # Методы добавления фигур
    def add_rectangle(self):
        self.shapes.add(RectangleShape(50, 50, 120, 80))
        self.update()

    def add_ellipse(self):
        self.shapes.add(EllipseShape(80, 80, 120, 80))
        self.update()

    def add_circle(self):
        self.shapes.add(CircleShape(120, 120, 80, 80))
        self.update()

    def add_triangle(self):
        self.shapes.add(TriangleShape(160, 160, 100, 80))
        self.update()

    def add_line(self):
        self.shapes.add(LineShape(200, 200, 120, 40))
        self.update()

    # Выбор цвета для выделенных фигур
    def set_color_selected(self):
        color = QColorDialog.getColor()
        if color.isValid():
            for s in self.shapes:
                if s.selected:
                    s.set_color(color)
            self.update()


# ГЛАВНОЕ ОКНО
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Лабораторная работа 4. Визуальный редактор")
        self.resize(900, 600)

        self.canvas = Canvas()
        self.setCentralWidget(self.canvas)

        menubar = self.menuBar()
        shape_menu = menubar.addMenu("Фигуры")
        color_menu = menubar.addMenu("Цвет")

        shape_menu.addAction(QAction("Прямоугольник", self, triggered=self.canvas.add_rectangle))
        shape_menu.addAction(QAction("Эллипс", self, triggered=self.canvas.add_ellipse))
        shape_menu.addAction(QAction("Круг", self, triggered=self.canvas.add_circle))
        shape_menu.addAction(QAction("Треугольник", self, triggered=self.canvas.add_triangle))
        shape_menu.addAction(QAction("Отрезок", self, triggered=self.canvas.add_line))

        color_menu.addAction(QAction("Выбрать цвет", self, triggered=self.canvas.set_color_selected))


app = QApplication(sys.argv)
window = MainWindow()
window.show()
sys.exit(app.exec_())