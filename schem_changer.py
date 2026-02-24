import nbtlib
import gzip
import io
import math
import numpy as np

class Changer:
    def __init__(self, filepath, text):
        # Collecting as much data as we need
        self.data = nbtlib.load(filepath)
        self.text_input = text
        self.filepath = filepath
        self.block_id_set = self.data["Palette"]
        self.palette_size = len(self.block_id_set)
        self.block_data = self.data["BlockData"]
        self.x_size = int(self.data["Width"])
        self.y_size = int(self.data["Height"])
        self.z_size = int(self.data["Length"])

    # Function return byte format in list/int value in correct order from binary string with unknown bits
    def value_block_data(self, bytes_amount: int):
        if bytes_amount is None:
            return [0]
        nbytes = max(1, (bytes_amount.bit_length() + 7) // 8)
        b = bytes_amount.to_bytes(nbytes, byteorder='big')
        return list(b)

    def find_torch_id(self):
        # Find int torch id in block pallete to use it in future in output schem
        torch_id = ""
        for name, value in self.block_id_set.items():
            if ("minecraft:redstone_wall_torch[facing=south,lit=true]" in name
                    or "minecraft:redstone_wall_torch[lit=true,facing=south]" in name
                    or "minecraft:redstone_wall_torch[lit=false,facing=south]" in name
                    or "minecraft:redstone_wall_torch[facing=south,lit=false]" in name):
                try:
                    torch_id = value
                    print(f"torch_id: {torch_id}")
                    return torch_id
                except Exception as e:
                    return e

    def find_air_id(self):
        # Find int air id in block pallete to use it in future in output schem
        air_id = ""
        for name, value in self.block_id_set.items():
            if "minecraft:air" in name:
                try:
                    air_id = value
                    print(f"air: {air_id}")
                    return air_id
                except Exception as e:
                    return e

    # The main function #1 for encoding data and work with it as a copy
    def encoder(self):
        # Looking for amount of block to use it in future as an entry point where we need to change byte data
        bytes_amount = len(self.block_data)
        len_bytes_seq = self.value_block_data(bytes_amount)

        with gzip.open(self.filepath, "rb") as f:
            raw_data = f.read()

        # Simple checker for this seq of bytes of block amount
        seq = bytes(len_bytes_seq)
        pos = None
        for i in range(len(raw_data) - len(seq) + 1):
            if raw_data[i:i + len(seq)] == seq:
                pos = i + len(seq)
                break
        if pos is None:
            raise ValueError("Unable to find sequence of blockdata lenght.")

        raw_block_bytes = raw_data[pos: pos + bytes_amount]

        # The main alghorithm to encode all bytes in correct order from seq of bytes to one int number per block
        blocks_for_matrix = []
        i = 0
        raw_list = list(raw_block_bytes)
        while i < len(raw_list):
            if raw_list[i] >= 128:
                if i + 1 >= len(raw_list):
                    raise ValueError("Error which was caused by incorrect BlockData format issues.")
                block = raw_list[i + 1] * 128 + (raw_list[i] - 128)
                i += 2
            else:
                block = raw_list[i]
                i += 1
            blocks_for_matrix.append(block)

        # Np matrix as 3d blocks structure
        block_matrix = np.array(blocks_for_matrix, dtype=int)
        block_matrix = block_matrix.reshape(self.y_size, self.z_size, self.x_size)
        print(block_matrix[0,0,0])
        return block_matrix

    # Function to change blocks (stupid logic, can be broken easily, nothing to discuss here)
    def changer(self, block_matrix):
        torch_id = self.find_torch_id()
        air_id = self.find_air_id()
        complied_text = self.text_complier(self.text_input)
        valid_y = {2, 7, 12, 17}
        for y in range(block_matrix.shape[0]):
            print(f"\nFloor {y}:")
            for z in range(block_matrix.shape[1]):
                for x in range(block_matrix.shape[2]):
                    value = block_matrix[y, z, x]
                    if y in valid_y and 14 <= z <= 138 and 18 <= x <= 48:
                        if x % 2 == 0 and z % 2 == 0:
                            block_matrix[y, z, x] = air_id
                            if len(complied_text) > 0:
                                symb = complied_text[0]
                                complied_text = complied_text[1:]
                                if symb == "1":
                                    block_matrix[y, z, x] = torch_id
                                    print("completed")
        return block_matrix

    def text_complier(self, text):
        # We expect always the same text input from our complier, so we creating clear text of valuable data
        text_output = ""
        if text:
            text = text.splitlines()
            for line in text:
                index_cut = line.find(":")
                line = line[index_cut + 2:]
                index_cut = line.find(",")
                line = line[:index_cut]
                text_output = text_output + line
                text_output = text_output.replace(" ", "")
        return text_output

    # The main function #2 for encoding data and work with it as a copy
    def decoder(self, block_matrix):
        # List from changed matrix creation
        block_list = []
        for el in block_matrix.flat:
            # If el is numpy(int64)
            el = int(el)
            # Reversed logic from encoder
            if el >= 128:
                second_value = el // 128
                main_value = 128 + (el - second_value * 128)
                block_list.append(main_value)
                block_list.append(second_value)
            else:
                block_list.append(el)

        new_block_bytes = bytes(block_list)
        new_bytes_amount = len(new_block_bytes)

        # Looking for length of block_data to change it in future in order to display all file correctly due to .schem format
        old_len_bytes_seq = bytes(self.value_block_data(len(self.block_data)))
        new_len_bytes_seq = bytes(self.value_block_data(new_bytes_amount))

        with gzip.open(self.filepath, "rb") as f:
            raw_data = f.read()

        found_at = None
        seq = old_len_bytes_seq
        for i in range(len(raw_data) - len(seq) + 1):
            if raw_data[i:i + len(seq)] == seq:
                found_at = i
                break
        if found_at is None:
            raise ValueError("Unable to find old lenght of block_data in file.")

        start_of_blockdata = found_at + len(seq)
        end_of_blockdata = start_of_blockdata + len(self.block_data)

        # Creating completed bytes data to zip. Final version to move it to minecraft
        updated_raw_data = bytearray()
        updated_raw_data += raw_data[:found_at]
        updated_raw_data += new_len_bytes_seq
        updated_raw_data += new_block_bytes
        updated_raw_data += raw_data[end_of_blockdata:]

        return bytes(updated_raw_data)

    # Function to interact with interface
    def change_from_interface(self, filepath_in, text, filepath_out):
        schem_object = Changer(filepath_in, text)
        matrix = schem_object.encoder()
        matrix_changed = schem_object.changer(matrix)
        byte_output = schem_object.decoder(matrix_changed)
        with gzip.open(filepath_out, "wb") as file:
            file.write(byte_output)



