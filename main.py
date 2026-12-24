from Model import Model
from View import View
from Controller import Controller

if __name__ == "__main__":
    model = Model()
    view = View()
    controller = Controller(model, view)
    view.mainloop()
