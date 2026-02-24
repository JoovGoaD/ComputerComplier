class InstructionSet:
    def __init__(self):
        self.instruction_dict_set = {"NOP": self.nop_func,
                              "ADD": self.add_func,
                              "SUB": self.sub_func,
                              "ORR": self.orr_func,
                              "AND": self.and_func,
                              "NOT": self.not_func,
                              "RSH": self.rsh_func,
                              "ADI": self.adi_func,
                              "LDI": self.ldi_func,
                              "STP": self.stp_func,
                              "JMP": self.jmp_func,
                              "CAL": self.cal_func,
                              "RET": self.ret_func,
                              "JIZ": self.jiz_func,
                              "JIN": self.jin_func,
                              "JIC": self.jic_func }
        self.string_counter = 0
        self.func_data_set = {}
        self.checker = False
    # Function to get general format of our data strings
    def format_text(self, text, format = "xxxx xxxx xxxx xxxx"):
        if len(text) != len(format):
            difference = (len(format) - len(text)) // 4
            for i in range(difference):
                text = "0000 " + text
            return text
        return text

    # Function to convery binary to hex
    def bin_to_hex(self, string):
        converted_data = ""
        string = string.replace(" ", "")
        for i in range(4):
            part = int(string[:4], 2)
            string = string[4:]
            try:
                converted_data += hex(int(part))[2:]
            except Exception as e:
                print(f"In line: {string} error with hex convertation, error logs: {e}")
                return "Hex Error"
        return converted_data.upper()

    # Function to clear all data which was used to prevent incorrect values and data outputs
    def clear_buffer(self):
        self.string_counter = 0
        self.func_data_set = {}
        self.checker = False
        print("Memory buffer cleared!")

    # Function to go throw all text and find if the functions was used(for call and jump functions)
    def go_throw_text(self, text):
        try:
            for line in text:
                line = line.strip()
                if line:
                    self.string_counter += 1
                    if not any(char.isdigit() for char in line):
                        # Looking for special pattern in text
                        func = line[:3].upper()
                        if not func in self.instruction_dict_set.keys():
                            self.func_data_set[self.string_counter] = line
                            self.string_counter -= 1
            self.checker = True
        except Exception as e:
            print(f"Unable to go throw the text, error: {e}")
        self.string_counter = 0
        print(self.func_data_set)

    # Main function to compile text
    def compile_text(self, text):
        clear_text = text.splitlines()
        compiled_text = ""
        while compiled_text == "":
            # Looking for all possible functions in code
            if self.checker == False:
                self.go_throw_text(clear_text)
            else:
                for line in clear_text:
                    line = line.strip()
                    if line:
                        if any(char.isdigit() for char in line):
                            func = line[:3].upper()
                            args = line[4:]
                            instruction = self.instruction_dict_set.get(func)
                            if instruction is not None:
                                try:
                                    result = instruction(args)
                                    hex_result = self.bin_to_hex(result)
                                    self.string_counter += 1
                                    compiled_text += str(self.string_counter) + ": " + result + " , hex: " + hex_result + "\n"
                                except Exception as e:
                                    print(f"Issue with compling line: {line}\n{e}")
                                    
                            else:
                                print(f"Can not find instruction in: {line}")
                        else:
                            func = line[:3].upper()
                            args = line[4:]
                            if func in self.instruction_dict_set.keys():
                                instruction = self.instruction_dict_set.get(func)

                                if not args.strip():
                                    try:
                                        result = instruction()
                                        hex_result = self.bin_to_hex(result)
                                        self.string_counter += 1
                                        compiled_text += str(self.string_counter) + ": " + result + " , hex: " + hex_result + "\n"
                                    except Exception as e:
                                        print(f"Issue with compling line: {line}\n{e}")

                                else:
                                    try:
                                        result = instruction(args)
                                        hex_result = self.bin_to_hex(result)
                                        self.string_counter += 1
                                        compiled_text += str(self.string_counter) + ": " + result + " , hex: " + hex_result + "\n"
                                    except Exception as e:
                                        print(f"Issue with compling line: {line}\n{e}")
        self.clear_buffer()
        return compiled_text

    def string_parser(self, string):
        parts = []
        while string:
            part, sep, string = string.partition(" ")
            parts.append(part)
            string = string.strip()
        return parts

    def nop_func(self, binary = "0000"):
        result = "0000 0000 0000 " + binary
        return result

    def add_func(self, string, binary="0010"):
        parts = self.string_parser(string)
        reg_des, reg_2, reg_3 = (format(int(p), '04b') for p in parts[:3])
        result = reg_des + " " + reg_2 + " " + reg_3 + " " + binary
        return result

    def sub_func(self, string, binary="0011"):
        parts = self.string_parser(string)
        reg_des, reg_2, reg_3 = (format(int(p), '04b') for p in parts[:3])
        result = reg_des + " " + reg_2 + " " + reg_3 + " " + binary
        return result

    def orr_func(self, string, binary="0100"):
        parts = self.string_parser(string)
        reg_des, reg_2, reg_3 = (format(int(p), '04b') for p in parts[:3])
        result = reg_des + " " + reg_2 + " " + reg_3 + " " + binary
        return result

    def and_func(self, string, binary="0101"):
        parts = self.string_parser(string)
        reg_des, reg_2, reg_3 = (format(int(p), '04b') for p in parts[:3])
        result = reg_des + " " + reg_2 + " " + reg_3 + " " + binary
        return result

    def not_func(self, string, binary="0110"):
        parts = self.string_parser(string)
        reg_1, reg_des = (format(int(p), '04b') for p in parts[:2])
        result = reg_1 + " " + reg_des + " " + "0000 " + binary
        return result

    def rsh_func(self, string, binary="0111"):
        parts = self.string_parser(string)
        reg_1, reg_des = (format(int(p), '04b') for p in parts[:2])
        result = reg_1 + " " + reg_des + " " + "0000 " + binary
        return result

    def adi_func(self, string, binary="1000"):
        parts = self.string_parser(string)
        reg_des = format(int(parts[0]), '04b')
        value = format(int(parts[1]), '08b')
        final = value[:4] + " " + value[4:]
        result = reg_des + " " + final + " " + binary
        return result

    def ldi_func(self, string, binary="1001"):
        parts = self.string_parser(string)
        reg_des = format(int(parts[0]), '04b')
        value = format(int(parts[1]), '08b')
        final = value[:4] + " " + value[4:]
        result = reg_des + " " + final + " " + binary
        return result

    def stp_func(self, binary="0001"):
        return ("0000 0000 0000 " + binary)

    def jmp_func(self, string, binary="1010"):
        parts = self.string_parser(string)
        try:
            string_value = format(int(parts[0]), '08b')
        except:
            string_value = parts[0]
            znak = string_value[:2]
            if znak == "++":
                string_value = 1 + self.string_counter + int(string_value[2:]) #сюда возможно лучше дописать +1
                string_value = format(int(string_value), '08b')
            elif znak == "--":
                #Тут может быть ошибка
                string_value = 1 + self.string_counter - int(string_value[2:]) #сюда возможно лучше дописать +1
                if string_value >= 0:
                    string_value = format(int(string_value), '08b')
                    final = string_value[:4] + " " + string_value[4:]
                    result = "0000 " + final + " " + binary
                    return result
                else:
                    raise ValueError("Incorrect jump adress")
            else:
                raise ValueError(f"Unkown sign: {znak}, for correct solution use '++' or '--'")
        final = string_value[:4] + " " + string_value[4:]
        result = "0000 " + final + " " + binary
        return result

    def cal_func(self, string, binary="1011"):
        parts = self.string_parser(string)
        try:
            string_value = format(int(parts[0]), '08b')
            final = string_value[:4] + " " + string_value[4:]
            result = "0000 " + final + " " + binary
            return result
        except:
            func_row = parts[0]
            try:
                for key, value in self.func_data_set.items():
                    if value == func_row:
                        func_row_binary = format(int(key), '08b')
                        break
                if func_row_binary is None:
                    return f"Unable to find function: {func_row}"
                final = func_row_binary[:4] + " " + func_row_binary[4:]
                result = "0000 " + final + " " + binary
                return result
            except:
                return f"Unable to find function: {func_row}"

    def ret_func(self, binary="1100"):
        return "0000 0000 0000 " + binary

    def jiz_func(self, string, binary="1101"):
        parts = self.string_parser(string)
        try:
            string_value = format(int(parts[0]), '08b')
        except:
            string_value = parts[0]
            znak = string_value[:2]
            if znak == "++":
                string_value = 1 + self.string_counter + int(string_value[2:])  # сюда возможно лучше дописать +1
                string_value = format(int(string_value), '08b')
            elif znak == "--":
                # Тут может быть ошибка
                string_value = 1 + self.string_counter - int(string_value[2:])  # сюда возможно лучше дописать +1
                if string_value >= 0:
                    string_value = format(int(string_value), '08b')
                    final = string_value[:4] + " " + string_value[4:]
                    result = "0000 " + final + " " + binary
                    return result
                else:
                    raise ValueError("Incorrect jump adress")
            else:
                raise ValueError(f"Unkown sign: {znak}, for correct solution use '++' or '--'")
        final = string_value[:4] + " " + string_value[4:]
        result = "0000 " + final + " " + binary
        return result

    def jin_func(self, string, binary="0001"):
        parts = self.string_parser(string)
        try:
            string_value = format(int(parts[0]), '08b')
        except:
            string_value = parts[0]
            znak = string_value[:2]
            if znak == "++":
                string_value = 1 + self.string_counter + int(string_value[2:])  # сюда возможно лучше дописать +1
                string_value = format(int(string_value), '08b')
            elif znak == "--":
                # Тут может быть ошибка
                string_value = 1 + self.string_counter - int(string_value[2:])  # сюда возможно лучше дописать +1
                if string_value >= 0:
                    string_value = format(int(string_value), '08b')
                    final = string_value[:4] + " " + string_value[4:]
                    result = "0000 " + final + " " + binary
                    return result
                else:
                    raise ValueError("Incorrect jump adress")
            else:
                raise ValueError(f"Unkown sign: {znak}, for correct solution use '++' or '--'")
        final = string_value[:4] + " " + string_value[4:]
        result = "0000 " + final + " " + binary
        return result

    def jic_func(self, string, binary="1111"):
        parts = self.string_parser(string)
        try:
            string_value = format(int(parts[0]), '08b')
        except:
            string_value = parts[0]
            znak = string_value[:2]
            if znak == "++":
                string_value = 1 + self.string_counter + int(string_value[2:])  # сюда возможно лучше дописать +1
                string_value = format(int(string_value), '08b')
            elif znak == "--":
                # Тут может быть ошибка
                string_value = 1 + self.string_counter - int(string_value[2:])  # сюда возможно лучше дописать +1
                if string_value >= 0:
                    string_value = format(int(string_value), '08b')
                    final = string_value[:4] + " " + string_value[4:]
                    result = "0000 " + final + " " + binary
                    return result
                else:
                    raise ValueError("Incorrect jump adress")
            else:
                raise ValueError(f"Unkown sign: {znak}, for correct solution use '++' or '--'")
        final = string_value[:4] + " " + string_value[4:]
        result = "0000 " + final + " " + binary
        return result

