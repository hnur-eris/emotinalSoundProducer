import sys
from PyQt5.QtWidgets import QApplication

from src.gui import EmotionSynthGUI


def main():
    app = QApplication(sys.argv)

    window = EmotionSynthGUI()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()