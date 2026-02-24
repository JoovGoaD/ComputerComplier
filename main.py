from logic import InstructionSet
from schem_changer import Changer
from interface import Interface


if __name__ == "__main__":
    comp = InstructionSet()

    app = Interface()
    app.run_app(
        compile_func=comp.compile_text,
        schem_updater_class=Changer
    )
