import sys
import numpy as np
import math
from PyQt5.QtWidgets import QApplication, QMainWindow, QPushButton, QVBoxLayout, QWidget,  QLineEdit, QLabel, QFormLayout, QSizePolicy
from PyQt5.QtWidgets import QMessageBox, QFileDialog,  QShortcut, QSplitter, QDesktopWidget
from PyQt5.QtGui import QDoubleValidator
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from PyQt5.QtCore import Qt

import pandas as pd
from PyQt5.QtGui import QKeySequence
import math

class InteractiveWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.temp_random_points = []  # Store the temporary random points

        self.setWindowTitle('Interactive Line Drawing and Random Points Sampling')
        self.setGeometry(0, 0, 800, 500)  # 先设置窗口大小，但位置设置为 (0, 0)
    
        # 调用函数，将窗口移动到屏幕中心
        self.center_window()

        # Create a splitter for dynamic resizing
        self.splitter = QSplitter(Qt.Horizontal)

        # Create a canvas for matplotlib plot
        self.canvas = FigureCanvas(Figure())
        # Add canvas to the splitter
        self.splitter.addWidget(self.canvas)
        self.ax = self.canvas.figure.add_subplot(111)
        self.ax.set_aspect('equal', adjustable='box')

        self.canvas.mpl_connect('motion_notify_event', self.on_mouse_move)

        # Create a vertical layout for inputs
        self.input_layout = QVBoxLayout()

        # Add Ctrl+Z for undoing the last action
        undo_shortcut = QShortcut(QKeySequence("Ctrl+Z"), self)
        undo_shortcut.activated.connect(self.undo_last_action)

        # Form layout for input fields
        self.form_layout = QFormLayout()
        
        # Input fields for start point
        self.start_x_input = QLineEdit(self)
        self.start_x_input.setValidator(QDoubleValidator(-1e6, 1e6, 6))
        self.start_x_input.setPlaceholderText("Enter Start X")
        self.form_layout.addRow(QLabel("Start X:"), self.start_x_input)

        self.start_y_input = QLineEdit(self)
        self.start_y_input.setValidator(QDoubleValidator(-1e6, 1e6, 6))
        self.start_y_input.setPlaceholderText("Enter Start Y")
        self.form_layout.addRow(QLabel("Start Y:"), self.start_y_input)

        # Set expanding policy for input fields and labels
        self.start_x_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        self.start_y_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)

        # Button to set the starting point
        self.set_start_point_button = QPushButton('Set Start Point', self)
        self.set_start_point_button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)  # Set expanding policy
        self.input_layout.addWidget(self.set_start_point_button)
        self.set_start_point_button.clicked.connect(self.set_start_point)

        # Add form layout to input layout
        self.input_layout.addLayout(self.form_layout)

        # Input fields for length and angle
        self.length_input = QLineEdit(self)
        self.length_input.setValidator(QDoubleValidator(-1e6, 1e6, 6))
        self.length_input.setPlaceholderText("Enter length")
        self.form_layout.addRow(QLabel("Length:"), self.length_input)

        self.angle_input = QLineEdit(self)
        self.angle_input.setValidator(QDoubleValidator(-360, 360, 6))
        self.angle_input.setPlaceholderText("Enter angle (degrees)")
        self.form_layout.addRow(QLabel("Angle:"), self.angle_input)

        # Set expanding policy for length and angle inputs
        self.length_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        self.angle_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)

        # Button to add line
        self.add_line_button = QPushButton('Add Line', self)
        self.add_line_button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)  # Set expanding policy
        self.input_layout.addWidget(self.add_line_button)
        self.add_line_button.clicked.connect(self.add_line)

        # Input field for number of random points
        self.num_points_input = QLineEdit(self)
        self.num_points_input.setValidator(QDoubleValidator(1, 1e6, 0))  # Validating as a positive integer
        self.num_points_input.setPlaceholderText("Enter number of random points")
        self.form_layout.addRow(QLabel("Number of Points:"), self.num_points_input)

        # Button to generate random points
        self.random_points_button = QPushButton('Generate Random Points', self)
        self.random_points_button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)  # Set expanding policy
        self.input_layout.addWidget(self.random_points_button)
        self.random_points_button.clicked.connect(self.generate_random_points)

        # Button to finish drawing
        self.finish_button = QPushButton('Finish Drawing to csv', self)
        self.finish_button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)  # Set expanding policy
        self.input_layout.addWidget(self.finish_button)
        self.finish_button.clicked.connect(self.finish_drawing)
        
        # Button to clear plot
        self.clear_button = QPushButton('Clear', self)
        self.clear_button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)  # Set expanding policy
        self.input_layout.addWidget(self.clear_button)
        self.clear_button.clicked.connect(self.clear_plot)

        # Create a widget for the input layout
        input_widget = QWidget()
        input_widget.setLayout(self.input_layout)

        # Add input widget to the splitter
        self.splitter.addWidget(input_widget)

        # Set the main widget
        self.setCentralWidget(self.splitter)

        # Variables to track drawing state and lines
        self.lines = []  # Store the lines as (start_x, start_y, end_x, end_y)
        self.is_drawing = True  # Flag to indicate if drawing is active
        self.current_start_point = None  # Track the current start point

        # Connect returnPressed signals to focus on the next input
        self.start_x_input.returnPressed.connect(self.start_y_input.setFocus)
        self.start_y_input.returnPressed.connect(self.length_input.setFocus)
        self.length_input.returnPressed.connect(self.angle_input.setFocus)
        self.angle_input.returnPressed.connect(self.num_points_input.setFocus)
        self.num_points_input.returnPressed.connect(self.random_points_button.setFocus)

        # Set the main widget
        self.setCentralWidget(self.splitter)

        # Variables to track drawing state and lines
        self.lines = []  # Store the lines as [(start_x, start_y, end_x, end_y), ...]
        self.is_drawing = True  # Flag to indicate if drawing is active
        self.current_start_point = None  # Track the current start point

        self.statusBar().showMessage("Welcome! Set a start point to begin.")
    
    def center_window(self):
        # 获取屏幕的几何信息
        screen = QDesktopWidget().screenGeometry()
        # 获取窗口的几何信息
        window_geometry = self.frameGeometry()
        
        # 计算窗口应该放置的位置，使其位于屏幕中心
        center_point = screen.center()
        window_geometry.moveCenter(center_point)
        
        # 移动窗口到计算后的中心点
        self.move(window_geometry.topLeft())


    def on_mouse_move(self, event):
        # Check if the event occurs within the plot area (axes)
        if event.inaxes == self.ax:
            # Get the current mouse position in data coordinates
            x, y = event.xdata, event.ydata
            # Update the status bar with the current coordinates
            self.statusBar().showMessage(f"Mouse Position: ({x:.6f}, {y:.6f})")
        else:
            # If the mouse is outside the axes, clear the status bar
            self.statusBar().clearMessage()
            
    def set_start_point(self):
        try:
            start_x = float(self.start_x_input.text())
            start_y = float(self.start_y_input.text())

            self.current_start_point = (start_x, start_y)
            self.ax.plot(start_x, start_y, 'bo')  # Plot the start point
            self.canvas.draw()

        except ValueError:
            print("Invalid start point input!")
        
        self.statusBar().showMessage(f"Start Point Set: ({start_x}, {start_y})")
   
    def add_line(self):
        if self.current_start_point is None:
            QMessageBox.warning(self, 'No Start Point', 'Please set a start point before adding a line.', QMessageBox.Ok)
            return  # No starting point set
        
        try:
            length = float(self.length_input.text()) if self.length_input.text() else None
            angle_deg = float(self.angle_input.text()) if self.angle_input.text() else None

            if length is None or length <= 0:
                raise ValueError("Length must be a positive number.")
            if angle_deg is None:
                raise ValueError("Angle cannot be empty.")

            # Convert angle to radians
            angle_rad = math.radians(angle_deg)

            # Calculate the end point using length and angle
            start_x, start_y = self.current_start_point
            end_x = start_x + length * math.cos(angle_rad)
            end_y = start_y + length * math.sin(angle_rad)

            self.lines.append((start_x, start_y, end_x, end_y))

            self.ax.plot([start_x, end_x], [start_y, end_y], 'r-')
            self.ax.plot(end_x, end_y, 'bo')
            self.canvas.draw()

            self.current_start_point = (end_x, end_y)
            self.length_input.clear()
            self.angle_input.clear()

        except ValueError as e:
            QMessageBox.warning(self, 'Invalid Input', str(e), QMessageBox.Ok)
        
        self.statusBar().showMessage(f"Add Lines, current end_point set: ({end_x}, {end_y})")

    def clear_plot(self):
        # Clear the plot and reset lines
        self.ax.clear()
        self.temp_random_points.clear()  # Clear the temporary points
        self.ax.set_aspect('equal', adjustable='box')  # Ensure aspect ratio remains equal after clearing
        self.lines = []
        self.current_start_point = None  # Reset start point
        self.canvas.draw()

        self.statusBar().showMessage("Cleared the plot.")

    def undo_last_action(self):
        if self.lines:
            # Remove the last line from the lines list
            self.lines.pop()
            # Clear the plot and redraw all remaining lines
            self.ax.cla()  # Clear the axes
            self.ax.set_aspect('equal', adjustable='box')

            # Redraw the remaining lines
            for line in self.lines:
                start_x, start_y, end_x, end_y = line
                self.ax.plot([start_x, end_x], [start_y, end_y], 'r-')
                self.ax.plot(end_x, end_y, 'bo')

            # Redraw the start point
            if self.current_start_point:
                self.ax.plot(self.current_start_point[0], self.current_start_point[1], 'bo')

            self.canvas.draw()
            self.statusBar().showMessage("Last action undone.")
        else:
            self.statusBar().showMessage("No actions to undo.")

    def finish_drawing(self):
        # Stop drawing mode
        self.is_drawing = False

        # Save the random points to a CSV file
        if self.temp_random_points:
            self.save_points_to_csv(self.temp_random_points)
            self.temp_random_points.clear()  # Clear the temporary points after saving
            self.random_points_generated = False  # Reset the flag
            self.statusBar().showMessage("Drawing finished. Random points saved to CSV file.")
    
    def generate_random_points(self):
        if not self.lines:
            print("No lines to sample from!")
            return []

        # Get the number of points from the input
        try:
            num_points = int(self.num_points_input.text())
            if num_points <= 0:
                raise ValueError("Number of points must be positive.")
        except ValueError:
            QMessageBox.warning(self, "Invalid Input", "Please enter a valid positive integer for number of points.")
            return []

        random_points = set()  # Use a set to avoid duplicates

        for line in self.lines:
            start_x, start_y, end_x, end_y = line

            # Generate points evenly spaced along the line, excluding endpoints
            for i in range(1, num_points + 1):  # Start from 1 to num_points inclusive
                t = i / (num_points + 1)  # t values range from (1/(num_points+1)) to (num_points/(num_points+1))

                # Parametric equation of the line to find a random point
                rand_x = (1 - t) * start_x + t * end_x
                rand_y = (1 - t) * start_y + t * end_y

                # Store random points as a tuple
                random_points.add((round(rand_x, 6), round(rand_y, 6)))

        # Convert the set to a list for plotting
        random_points = list(random_points)
        random_points = [point for point in random_points if point not in self.temp_random_points]  # Remove duplicates

        # Clear previous random points from the plot
        # self.ax.cla()  # Clear the axes

        # Plot the random points
        if random_points:
            rand_x_coords, rand_y_coords = zip(*random_points)
            self.ax.plot(rand_x_coords, rand_y_coords, 'go')  # Plot the random points in green
            self.canvas.draw()

            # Store the random points in the temporary variable
            self.temp_random_points.extend(random_points)

            # Print the random points
            for point in random_points:
                print(f"Random Point: ({point[0]:.6f}, {point[1]:.6f})")
        else:
            print("No unique random points generated.")   

        self.statusBar().showMessage(f"Generated {len(random_points)} random points.")

    def save_points_to_csv(self, random_points):
        # Get file name and location from the user
        options = QFileDialog.Options()
        file_name, _ = QFileDialog.getSaveFileName(self, "Save Random Points", "", "CSV Files (*.csv);;All Files (*)", options=options)
        
        if file_name:
            # Create a DataFrame from the points
            df = pd.DataFrame(random_points, columns=['X', 'Y'])
            # Save to CSV
            df.to_csv(file_name, index=False)
            QMessageBox.information(self, "Success", f"Random points saved to {file_name}")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = InteractiveWindow()
    window.show()
    sys.exit(app.exec_())

