
import os
import datetime
import matplotlib.pyplot as plt
from typing import List, Tuple, Optional

class CalculationLogger:
    def __init__(self, operation_name: str, output_dir: str = "reports"):
        self.operation_name = operation_name
        self.output_dir = output_dir
        self.images_dir = os.path.join(output_dir, "images")
        
        # Ensure directories exist
        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(self.images_dir, exist_ok=True)
        
        self.timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        self.filename = f"{operation_name}_{self.timestamp}.md"
        self.filepath = os.path.join(self.output_dir, self.filename)
        
        self.lines = []
        self._add_header()

    def _add_header(self):
        self.lines.append(f"# Calculation Report: {self.operation_name}")
        self.lines.append(f"**Date:** {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.lines.append("")

    def log_input(self, name: str, value: any, unit: str = ""):
        """Log an input parameter."""
        # Clean formulation for inputs
        self.lines.append(f"- **{name}**: `{value}` {unit}")

    def log_section(self, title: str):
        """Start a new section."""
        self.lines.append(f"\n## {title}")

    def log_step(self, description: str, equation: str = None, result: str = None):
        """Log a calculation step."""
        self.lines.append(f"\n### {description}")
        if equation:
            self.lines.append(f"**Equation:**")
            self.lines.append(f"```math\n{equation}\n```")
        if result:
            self.lines.append(f"**Result:** `{result}`")

    def add_plot(self, title: str, x_data: List[float], y_data: List[float], x_label: str, y_label: str):
        """Generate and embed a plot."""
        plt.figure(figsize=(10, 6))
        plt.plot(x_data, y_data, marker='o')
        plt.title(title)
        plt.xlabel(x_label)
        plt.ylabel(y_label)
        plt.grid(True)
        
        # Sanitize title for filename
        clean_title = title.lower().replace(" ", "_").replace("/", "_").replace("(", "").replace(")", "").replace("%", "pct")
        image_filename = f"{clean_title}_{self.timestamp}.png"
        image_path = os.path.join(self.images_dir, image_filename)
        
        plt.savefig(image_path)
        plt.close()
        
        # Add relative path to markdown
        rel_path = os.path.join("images", image_filename)
        self.lines.append(f"\n![{title}]({rel_path})")
        self.lines.append(f"*{title}*")

    def add_dual_axis_plot(self, title: str, x_data: List[float], 
                          y1_data: List[float], y1_label: str, 
                          y2_data: List[float], y2_label: str, 
                          x_label: str):
        """Generate and embed a dual-axis plot."""
        fig, ax1 = plt.subplots(figsize=(10, 6))
        
        # Plot 1 (Left Axis)
        color = 'tab:blue'
        ax1.set_xlabel(x_label)
        ax1.set_ylabel(y1_label, color=color)
        ax1.plot(x_data, y1_data, color=color, marker='o', label=y1_label)
        ax1.tick_params(axis='y', labelcolor=color)
        ax1.grid(True)
        
        # Plot 2 (Right Axis)
        ax2 = ax1.twinx()  
        color = 'tab:red'
        ax2.set_ylabel(y2_label, color=color) 
        ax2.plot(x_data, y2_data, color=color, marker='x', linestyle='--', label=y2_label)
        ax2.tick_params(axis='y', labelcolor=color)
        
        plt.title(title)
        fig.tight_layout()  
        
        # Sanitize title for filename
        clean_title = title.lower().replace(" ", "_").replace("/", "_").replace("(", "").replace(")", "").replace("%", "pct")
        image_filename = f"{clean_title}_{self.timestamp}.png"
        image_path = os.path.join(self.images_dir, image_filename)
        
        plt.savefig(image_path)
        plt.close()
        
        # Add relative path to markdown
        rel_path = os.path.join("images", image_filename)
        self.lines.append(f"\n![{title}]({rel_path})")
        self.lines.append(f"*{title}*")

    def add_multi_line_plot(self, title: str, x_data: List[float], 
                           y_datasets: dict, x_label: str, y_label: str):
        """
        Generate and embed a plot with multiple lines sharing the same X axis.
        y_datasets: dict of "Label" -> [y_values]
        """
        plt.figure(figsize=(10, 6))
        
        for label, y_data in y_datasets.items():
            if len(y_data) == len(x_data):
                plt.plot(x_data, y_data, marker='o', label=label)
            else:
                print(f"Warning: Data length mismatch for {label}")
                
        plt.title(title)
        plt.xlabel(x_label)
        plt.ylabel(y_label)
        plt.legend()
        plt.grid(True)
        
        # Sanitize title for filename
        clean_title = title.lower().replace(" ", "_").replace("/", "_").replace("(", "").replace(")", "").replace("%", "pct")
        image_filename = f"{clean_title}_{self.timestamp}.png"
        image_path = os.path.join(self.images_dir, image_filename)
        
        plt.savefig(image_path)
        plt.close()
        
        # Add relative path to markdown
        rel_path = os.path.join("images", image_filename)
        self.lines.append(f"\n![{title}]({rel_path})")
        self.lines.append(f"*{title}*")

    def log_text(self, text: str):
        self.lines.append(text)

    def write(self):
        """Write the report to file."""
        with open(self.filepath, "w") as f:
            f.write("\n".join(self.lines))
        return self.filepath
