""" Interpret.py

    Author: Rene Ceska
    Date:  10.4.2023
"""

import xml.etree.ElementTree as ET
import sys
import argparse
import os
from enum import Enum


class validator(object):


    def tryInt(self, value):
        """tries to convert value to int, throws error if not possible

        Args:
            value (str): value to convert

        Returns:
            int: converted value
        """
        try:
            return int(value)
        except ValueError:
            sys.stderr.write("Invalid integer value: "+ str(value) + "\n")
            exit(32)

    def tryFloat(self, value):
        """tries to convert value to float, throws error if not possible

        Args:
            value (str): value to convert

        Returns:
            float: converted value
        """
        try:
            if type(value) is str:
                try:
                    return float.fromhex(value)
                except TypeError:
                    return float(value)
            elif type(value) is float:
                return value
            elif type(value) is int:
                return float(value)
            else :
                sys.stderr.write("Invalid float type: "+ str(value) + "\n")
                exit(32)
        except TypeError:
            sys.stderr.write("Invalid float type: "+ str(value) + "\n")
            exit(32)

    def tryIntNoErr(self, value):
        """tries to convert value to int, returns None if not possible

        Args:
            value (str): value to convert

        Returns:
                int: converted value"""
        try:
            return int(value)
        except ValueError:
            return None

    def tryFloatNoErr(self, value):
        """tries to convert value to float, returns None if not possible

        Args:
            value (str): value to convert

        Returns:
            float: converted value
        """
        try:
            return float.fromhex(value)
        except ValueError:
            return None


    def tryBool(self, value):
        """tries to convert value to bool, throws error if not possible

        Args:
            value (str): value to convert

        Returns:
            bool: converted value
        """
        if (value.lower() == "true"):
            return True
        else:
            return False

    def convertString(self, value):
        """converts escaped string to normal string, throws error if not possible

        Args:
            value (str): string to convert

        Returns:
            str: converted string
        """
        if (value == None):
            return ""
        if (type(value) is not str):
            sys.stderr.write("Value must be string: \n")
            exit(32)

        out = value
        for i in range(0, len(value)):
            if (value[i] == "\\" and i+3 < len(value)):
                 out = out.replace(value[i:i+4],chr(self.tryInt(value[i+1:i+4])))
        return out

    def convertStringNoError(self, value):
        """converts escaped string to normal string, returns None if not possible

        Args:
            value (str): string to convert

        Returns:
            str: converted string
        """
        if (value == None):
            return ""
        if (type(value) is not str):
            return None

        out = value
        for i in range(0, len(value)):
            if (value[i] == "\\" and i+3 < len(value)):
                 out = out.replace(value[i:i+4],chr(self.tryInt(value[i+1:i+4])))
        return out

    def v_program(self, program):
        """validates program

        Args:
            program (ET.Element): program to validate

        Returns:
            bool: true if valid
        """

        #check root element
        if program.tag == "program":
            if "language" not in program.attrib:
                sys.stderr.write("Invalid tag!\n")
                exit(32)
            if program.attrib["language"] != "IPPcode23":
                sys.stderr.write("Invalid language!\n")
                exit(32)
        else:
            sys.stderr.write("Invalid program!\n")
            exit(32)

        for child in program:
            self._v_instruction(child)



    def _v_instruction(self, instruction):
        """validates instruction

        Args:
            instruction (ET.Element): instruction to validate

        Returns:
            bool: true if valid"""

        #stores name and number of arguments of each instruction
        arg_num = {"MOVE": 2,
                        "CREATEFRAME": 0,
                        "PUSHFRAME": 0,
                        "POPFRAME": 0,
                        "DEFVAR": 1,
                        "CALL": 1,
                        "RETURN": 0,
                        "PUSHS": 1,
                        "POPS": 1,
                        "ADD": 3,
                        "SUB": 3,
                        "MUL": 3,
                        "DIV": 3,
                        "IDIV": 3,
                        "LT": 3,
                        "GT": 3,
                        "EQ": 3,
                        "AND": 3,
                        "OR": 3,
                        "NOT": 2,
                        "INT2CHAR": 2,
                        "STRI2INT": 3,
                        "READ": 2,
                        "WRITE": 1,
                        "CONCAT": 3,
                        "STRLEN": 2,
                        "GETCHAR": 3,
                        "SETCHAR": 3,
                        "TYPE": 2,
                        "LABEL": 1,
                        "JUMP": 1,
                        "JUMPIFEQ": 3,
                        "JUMPIFNEQ": 3,
                        "EXIT": 1,
                        "DPRINT": 1,
                        "BREAK": 0,
                        "ADDS": 0,
                        "SUBS": 0,
                        "MULS": 0,
                        "IDIVS": 0,
                        "DIVS": 0,
                        "LTS": 0,
                        "GTS": 0,
                        "EQS": 0,
                        "ANDS": 0,
                        "ORS": 0,
                        "NOTS": 0,
                        "INT2CHARS": 0,
                        "STRI2INTS": 0,
                        "JUMPIFEQS": 1,
                        "JUMPIFNEQS": 1,
                        "CLEARS": 0,
                        "INT2FLOAT": 2,
                        "FLOAT2INT": 2,
                        "INT2FLOATS": 0,
                        "FLOAT2INTS": 0}

        if instruction.tag == "instruction":
            if "opcode" not in instruction.attrib:
                sys.stderr.write("Invalid tag!\n")
                exit(32)
            if "order" not in instruction.attrib:
                sys.stderr.write("Invalid tag!\n")
                exit(32)
            if not self.tryInt(instruction.attrib["order"])>=0:
                sys.stderr.write("Invalid instruction!\n")
                exit(32)
        else:
            sys.stderr.write("Invalid instruction!\n")
            exit(32)

        if not instruction.attrib["opcode"].upper() in arg_num:
            sys.stderr.write("Invalid instruction!\n")
            exit(32)
        if len(instruction) != arg_num[instruction.attrib["opcode"].upper()]:
            sys.stderr.write("Invalid number of arg!\n")
            exit(32)

        inslen = len(instruction)
        if inslen > 0 and instruction.find("arg1") is None:
            sys.stderr.write("Invalid instruction!\n")
            exit(32)
        if inslen > 1 and instruction.find("arg2") is None:
            sys.stderr.write("Invalid instruction!\n")
            exit(32)
        if inslen > 2 and instruction.find("arg3") is None:
            sys.stderr.write("Invalid instruction!\n")
            exit(32)

        for child in instruction:
            self._v_arg(child)

    def _v_arg(self, arg):
        """validates arg

        Args:
            arg1 (ET.Element): arg1 to validate

        Returns:
            bool: true if valid
        """
        if arg.tag == "arg1" or arg.tag == "arg2" or arg.tag == "arg3":
            if "type" not in arg.attrib:
                sys.stderr.write("Invalid attribute!\n")
                exit(32)
        else:
            sys.stderr.write("Invalid instruction!\n")
            exit(32)
class Stack(validator):
    def __init__(self):
        self._stack = []

    def push(self, value, vt):
        """pushes value to stack

        Args:
            value (any): value to push to stack
        """
        self._stack.append([value,vt])

    def pop(self):
        """pops value from stack

        Returns:
            any: value from stack
        """
        if len(self._stack) == 0:
            sys.stderr.write("Empty stack error!\n")
            exit(56)
        tmp = self._stack.pop()

        match tmp[1]:
            case var_type.int_type:
                tmp[0] = self.tryInt(tmp[0])
            case var_type.float_type:
                tmp[0] = self.tryFloat(tmp[0])
            case var_type.string_type:
                tmp[0] = self.convertString(tmp[0])
            case var_type.nil_type:
                tmp[0] = None
            case _:
                pass

        return tmp

    def clear(self):
        """clears stack"""
        self._stack = []

    def __len__(self):
        return len(self._stack)


class Framing(object):

    @property
    def tf(self):
        """returns temporary frame"""
        if (self._tf is None):  # check if tf is null
            sys.stderr.write("TF is undefined!\n")
            exit(55)
        else:
            return self._tf

    @property
    def lf(self):
        """returns local frame"""
        if (len(self._lfStack) == 0):
            sys.stderr.write("LF Stack is empty!\n")
            exit(55)
        return self._lfStack[-1]

    @property
    def gf(self):
        """returns global frame"""
        return self._gf

    def get_label_order(self, name):
        """returns labels order

        Args:
            name (string): name of label

        Returns:
            int: label order
        """
        if name in self._labels:
            return int(self._labels[name]) - 1
        else:
            sys.stderr.write("undefined label \"" + name + "\"!\n")
            exit(52)

    def add_label(self, name, order):
        """adds label to labels

        Args:
            name (string): name of label
            order (int): label order
        """
        if name in self._labels:
            sys.stderr.write("Label \"" + name + "\" already exists!\n")
            exit(52)
        else:
            self._labels[name] = order

    def __init__(self):
        self._labels = {}
        self._lfStack = []
        self._gf = frame()
        self._tf = None;

    def create_frame(self):
        """creates temporary frame as described in createframe instruction in IPPcode23
        """
        self._tf = frame()

    def push_frame(self):
        """pushes temporary frame to local frame stack as described in pushframe instruction in IPPcode23
        """
        if self._tf is None:
            sys.stderr.write("TF doesn't undefined!\n")
            exit(55)
        self._lfStack.append(self._tf)
        self._tf = None

    def pop_frame(self):
        """pops temporary frame from local frame stack as described in popframe instruction in IPPcode23
        """
        if len(self._lfStack) == 0:
            sys.stderr.write("LF Stack is empty!\n")
            exit(55)
        self._tf = self._lfStack.pop()


class frame(object):
    def __init__(self):
        self._vars = {}

    def getvar(self, name):
        """returns variable from frame

        Args:
            name (string): name of variable

        Returns:
            var: variable
        """
        if name in self._vars:
            return self._vars[name]
        else:
            sys.stderr.write("undefined variable \"" + name + "\"!\n")
            exit(54)

    def defvar(self, name):
        """defines variable in frame

        Args:
            name (string): name of variable

        Returns:
            var: variable
        """
        if name in self._vars:
            sys.stderr.write("redefinition of variable \"" + name + "\"!\n")
            exit(52)
        else:
            self._vars[name] = var(name, None)
            self._vars[name].var_typep = var_type.none_type

    def setvar(self, name, value, vt):
        """setts variable in frame

        Args:
            name (string): name of variable

        Returns:
            var: variable
        """
        if name in self._vars:
            self._vars[name].value = value
            self._vars[name].var_typep = vt
        else:
            sys.stderr.write("undefined variable \"" + name + "\"!\n")
            exit(54)


class var(object):
    def __init__(self, name, value):
        self._name = name
        self._value = value
        self._var_typep = var_type.none_type

    @property
    def value(self):
        """returns value of variable"""
        return self._value

    @value.setter
    def value(self, value):
        """sets value of variable"""
        self._value = value

    @property
    def var_typep(self):
        """returns type of variable"""
        return self._var_typep

    @var_typep.setter
    def var_typep(self, vt):
        """sets type of variable"""
        self._var_typep = vt


class var_type(Enum):
    int_type = 1
    string_type = 2
    bool_type = 3
    float_type = 4
    nil_type = 5
    none_type = 6




class interpret(validator):
    def __init__(self):
        self._framing = Framing()
        self._instruction_pointer = 0
        self._ret_pointer = []
        self._stack = Stack()

    def interpret_code(self, xml_file):
        try:
            code = ET.parse(xml_file)
        except ET.ParseError as err:
            sys.stderr.write("Invalid XML file. ERR: " +str(err.code)+   " on line: "+ str(err.position)+ "\n")
            exit(31)
        root = code.getroot()

        #validate program
        self.v_program(root)

        #sort instructions by oder attribute
        root[:] = sorted(root, key=lambda child: (child.tag,int(child.get('order'))))

        for instruction in root:
            for child in instruction:
                if (child.text is not None):
                    child.text = child.text.strip()
        #check for zero order attribute
        if (len(root) > 0 and root[0].get('order') == "0"):
            sys.stderr.write("Order cant be zero!\n")
            exit(32)
        #check for duplicit order attribute
        for i in range(len(root)-1):
            if (root[i].get('order') == root[i+1].get('order')):
                sys.stderr.write("Duplicit order attribute!\n")
                exit(32)

        instruction_pointer = 1
        for instruction in root:
            if (instruction.attrib["opcode"] == "LABEL"):
                self._framing.add_label(
                    instruction.find("arg1").text, instruction_pointer)
            instruction_pointer += 1

        count = len(root)

        # main loop for interpreting instructions
        while self._instruction_pointer < count:
            match root[self._instruction_pointer].attrib["opcode"].upper():
                case "WRITE":
                    self._write(root[self._instruction_pointer])
                case "READ":
                    self._read(root[self._instruction_pointer])
                case "DEFVAR":
                    self._defvar(root[self._instruction_pointer])
                case "MOVE":
                    self._move(root[self._instruction_pointer])
                case "JUMP":
                    self._instruction_pointer = self._framing.get_label_order(
                        root[self._instruction_pointer][0].text)
                    continue
                case "CALL":
                    self._ret_pointer.append(self._instruction_pointer)
                    self._instruction_pointer = self._framing.get_label_order(
                        root[self._instruction_pointer][0].text) -1
                case "RETURN":
                    if len(self._ret_pointer) == 0:
                        sys.stderr.write("Call Stack is empty\n!\n")
                        exit(56)
                    self._instruction_pointer = self._ret_pointer.pop()
                case "DPRINT":
                    self._dprint(root[self._instruction_pointer])
                case "LABEL":
                    pass
                case "JUMPIFEQ":
                    self._jumpifeq(root[self._instruction_pointer])
                case "JUMPIFNEQ":
                    self._jumpifneq(root[self._instruction_pointer])
                case "CREATEFRAME":
                    self._framing.create_frame()
                case "PUSHFRAME":
                    self._framing.push_frame()
                case "POPFRAME":
                    self._framing.pop_frame()
                case "TYPE":
                    self._type(root[self._instruction_pointer])
                case "EXIT":
                    self._exit(root[self._instruction_pointer])
                case "ADD": #arithmetic
                    self._add(root[self._instruction_pointer])
                case "SUB":
                    self._sub(root[self._instruction_pointer])
                case "MUL":
                    self._mul(root[self._instruction_pointer])
                case "IDIV":
                    self._idiv(root[self._instruction_pointer])
                case "DIV" :
                    self._div(root[self._instruction_pointer])
                case "PUSHS":
                    self._pushs(root[self._instruction_pointer])
                case "POPS":
                    self._pops(root[self._instruction_pointer])
                case "ADDS":
                    self._adds(root[self._instruction_pointer])
                case "SUBS":
                    self._subs(root[self._instruction_pointer])
                case "MULS":
                    self._muls(root[self._instruction_pointer])
                case "IDIVS":
                    self._idivs(root[self._instruction_pointer])
                case "DIVS":
                    self._divs(root[self._instruction_pointer])
                case "LT":
                    self._lt(root[self._instruction_pointer])
                case "GT":
                    self._gt(root[self._instruction_pointer])
                case "EQ":
                    self._eq(root[self._instruction_pointer])
                case "LTS":
                    self._lts(root[self._instruction_pointer])
                case "GTS":
                    self._gts(root[self._instruction_pointer])
                case "EQS":
                    self._eqs(root[self._instruction_pointer])
                case "AND":
                    self._and(root[self._instruction_pointer])
                case "OR":
                    self._or(root[self._instruction_pointer])
                case "NOT":
                    self._not(root[self._instruction_pointer])
                case "ANDS":
                    self._ands(root[self._instruction_pointer])
                case "ORS":
                    self._ors(root[self._instruction_pointer])
                case "NOTS":
                    self._nots(root[self._instruction_pointer])
                case "INT2CHAR":
                    self._int2char(root[self._instruction_pointer])
                case "STRI2INT":
                    self._stri2int(root[self._instruction_pointer])
                case "INT2CHARS":
                    self._int2chars(root[self._instruction_pointer])
                case "STRI2INTS":
                    self._stri2ints(root[self._instruction_pointer])
                case "CONCAT":
                    self._concat(root[self._instruction_pointer])
                case "STRLEN":
                    self._strlen(root[self._instruction_pointer])
                case "GETCHAR":
                    self._getchar(root[self._instruction_pointer])
                case "SETCHAR":
                    self._setchar(root[self._instruction_pointer])
                case "JUMPIFEQS":
                    self._jumpifeqs(root[self._instruction_pointer])
                case "JUMPIFNEQS":
                    self._jumpifneqs(root[self._instruction_pointer])
                case "CLEARS":
                    self._stack.clear()
                case "FLOAT2INT":
                    self._float2int(root[self._instruction_pointer])
                case "INT2FLOAT":
                    self._int2float(root[self._instruction_pointer])
                case "FLOAT2INTS":
                    self._float2ints(root[self._instruction_pointer])
                case "INT2FLOATS":
                    self._int2floats(root[self._instruction_pointer])
                case _:
                    sys.stderr.write("Unknown instruction\n")
                    exit(31)
            self._instruction_pointer += 1

    def _get_value_from_arg(self, var):
        """returns value of variable or constant

           Args:
                var (string): variable in format frame@name"""
        if (var.attrib["type"] == "var"):
            return self._get_var_from_frame(var.text).value
        else:
            match var.attrib["type"]:
                case "int":
                    return self.tryInt(var.text)
                case "string":
                    return self.convertString(var.text)
                case "bool":
                    return self.tryBool(var.text)
                case "float":
                    return self.tryFloat(var.text)
                case "nil":
                    return None
                case _:
                    sys.stderr.write("Unknown type!\n")
                    exit(32)

    def _get_type_from_arg(self, var):
        """returns type of constant

           Args:
                var (string): variable in format frame@name"""
        if (var.attrib["type"] == "var"):
            return self._get_var_from_frame(var.text).var_typep
        else:
            match var.attrib["type"]:
                case "int":
                    return var_type.int_type
                case "string":
                    return var_type.string_type
                case "bool":
                    return var_type.bool_type
                case "float":
                    return var_type.float_type
                case "nil":
                    return var_type.nil_type
                case _:
                    sys.stderr.write("Unknown type")
                    exit(32)

    def _get_var_from_frame(self, var):
        """returns variable from frame

        Args:
            var (string): variable in format frame@name"""
        match var.split("@")[0].lower():
            case "gf":
                return self._framing.gf.getvar(var.split("@")[1])
            case "lf":
                return self._framing.lf.getvar(var.split("@")[1])
            case "tf":
                return self._framing.tf.getvar(var.split("@")[1])
            case _:
                sys.stderr.write("Unknown frame:" + var.split("@")[0])
                exit(55)

    def _set_var_in_frame(self, var, value, vt):
        """sets variable in frame

        Args:
            var (string): variable in format frame@name
            value (string/int/float/bool/nil): value of variable"""
        match var.split("@")[0].lower():
            case "gf":
                self._framing.gf.setvar(var.split("@")[1], value, vt)
            case "lf":
                self._framing.lf.setvar(var.split("@")[1], value,vt)
            case "tf":
                self._framing.tf.setvar(var.split("@")[1], value,vt)
            case _:
                sys.stderr.write("Unknown frame:" + var.split("@")[0])
                exit(55)

    # _______________________________________________instructions_______________________________________________________________________________________
    def _eq_vars(self, var1, var2):
        if((self._get_type_from_arg(var1) == var_type.nil_type and self._get_type_from_arg(var2) == var_type.nil_type)):
            return True
        elif((self._get_type_from_arg(var1) != var_type.nil_type and self._get_type_from_arg(var2) == var_type.nil_type) or (self._get_type_from_arg(var1) == var_type.nil_type and self._get_type_from_arg(var2) != var_type.nil_type)):
            return False

        if(self._get_type_from_arg(var1) != self._get_type_from_arg(var2)):
            sys.stderr.write("Cant compare different types: \n" + self._get_type_from_arg(var1).name + " and " + self._get_type_from_arg(var2).name + "\n")

            exit(53)
        if (self._get_value_from_arg(var1) == self._get_value_from_arg(var2)):
           return True

    def _eq_vars_stack(self, var1, var2):
        if((var1[1] == var_type.nil_type and var2[1] == var_type.nil_type)):
            return True
        elif((var1[1] != var_type.nil_type and var2[1] == var_type.nil_type) or (var1[1] == var_type.nil_type and var2[1] != var_type.nil_type)):
            return False

        if(var1[1] != var2[1]):
            sys.stderr.write("Cant compare different types: \n" + var1[1].name + " and " + var2[1].name + "\n")

            exit(53)
        if (var1[0] == var2[0]):
           return True


    def _write(self, instruction):
        if (self._get_type_from_arg(instruction.find("arg1")) == var_type.none_type):
            sys.stderr.write("Uset varriable")
            exit(56)

        if (self._get_type_from_arg(instruction.find("arg1")) == var_type.nil_type):
            print("", end = '')
        elif(self._get_type_from_arg(instruction.find("arg1")) == var_type.bool_type): #small first letter on bool
            if (self._get_value_from_arg(instruction.find("arg1"))):
                print("true", end = '')
            else:
                print("false", end = '')
        elif (self._get_type_from_arg(instruction.find("arg1")) == var_type.float_type):
            print(self.tryFloat(self._get_value_from_arg(instruction.find("arg1"))).hex(), end = '')
        else:
            print(self._get_value_from_arg(instruction.find("arg1")), end = '')

    def _dprint(self, instruction):
        if(self._get_type_from_arg(instruction.find("arg1")) == var_type.bool_type): #small first letter on bool
            if (self._get_value_from_arg(instruction.find("arg1"))):
                sys.stderr.write("true")
            else:
                sys.stderr.write("false")
        else:
            sys.stderr.write(self._get_value_from_arg(instruction.find("arg1")))

    def _read(self, instruction):

        try:
            tmp = input()
            match instruction.find("arg2").text:
                case "int":
                    if self.tryIntNoErr(tmp) == None:
                        self._set_var_in_frame(instruction.find("arg1").text, None, var_type.nil_type)
                    else:
                        self._set_var_in_frame(instruction.find("arg1").text, tmp, var_type.int_type)
                case "bool":
                    self._set_var_in_frame(instruction.find("arg1").text, self.tryBool(tmp), var_type.bool_type)
                case "string":
                    if self.convertStringNoError(tmp) == None:
                        self._set_var_in_frame(instruction.find("arg1").text, None, var_type.nil_type)
                    else:
                        self._set_var_in_frame(instruction.find("arg1").text, tmp, var_type.string_type)
                case "float":
                    if self.tryFloatNoErr(tmp) == None:
                        self._set_var_in_frame(instruction.find("arg1").text, None, var_type.nil_type)
                    else:
                        self._set_var_in_frame(instruction.find("arg1").text, tmp, var_type.float_type)
                case _:
                    sys.stderr.write("Unknown type")
                    exit(32)
        except EOFError:
             self._set_var_in_frame(instruction.find("arg1").text, None, var_type.nil_type)

    def _defvar(self, instruction):
        var = instruction.find("arg1").text
        match var.split("@")[0].lower():
            case "gf":
                self._framing.gf.defvar(var.split("@")[1])
            case "lf":
                self._framing.lf.defvar(var.split("@")[1])
            case "tf":
                self._framing.tf.defvar(var.split("@")[1])
            case _:
                sys.stderr.write("Unknown frame")
                exit(55)

    def _move(self, instruction):
        if (self._get_type_from_arg(instruction.find("arg2")) == var_type.none_type):
            sys.stderr.write("Varriable is unset")
            exit(56)

        self._set_var_in_frame(instruction.find("arg1").text, self._get_value_from_arg(instruction.find("arg2")), self._get_type_from_arg(instruction.find("arg2")))

    def _jumpifeq(self, instruction):
        if (self._get_type_from_arg(instruction.find("arg2")) == var_type.none_type or self._get_type_from_arg(instruction.find("arg3")) == var_type.none_type):
            sys.stderr.write("Varriable is unset")
            exit(56)
        if (self._eq_vars(instruction.find("arg2"), instruction.find("arg3"))):
            self._instruction_pointer = int(self._framing.get_label_order(instruction.find("arg1").text))


    def _jumpifneq(self, instruction):
        if (self._get_type_from_arg(instruction.find("arg2")) == var_type.none_type or self._get_type_from_arg(instruction.find("arg3")) == var_type.none_type):
            sys.stderr.write("Varriable is unset")
            exit(56)

        if (not self._eq_vars(instruction.find("arg2"), instruction.find("arg3"))):
            self._instruction_pointer = int(self._framing.get_label_order(instruction.find("arg1").text))

    #arithmetic
    def _add(self, instruction):
        if (self._get_type_from_arg(instruction.find("arg2")) == var_type.none_type or self._get_type_from_arg(instruction.find("arg3")) == var_type.none_type):
            sys.stderr.write("Varriable is unset")
            exit(56)


        if (self._get_type_from_arg(instruction.find("arg2")) == var_type.int_type and self._get_type_from_arg(instruction.find("arg3")) == var_type.int_type):
            self._set_var_in_frame(instruction.find("arg1").text, self.tryInt(self._get_value_from_arg(instruction.find("arg2"))) + self.tryInt(self._get_value_from_arg(instruction.find("arg3"))),var_type.int_type)
        elif (self._get_type_from_arg(instruction.find("arg2")) == var_type.float_type and self._get_type_from_arg(instruction.find("arg3")) == var_type.float_type):
            self._set_var_in_frame(instruction.find("arg1").text, self.tryFloat(self._get_value_from_arg(instruction.find("arg2"))) + self.tryFloat(self._get_value_from_arg(instruction.find("arg3"))),var_type.float_type)
        else:
            sys.stderr.write("Invalid types: " + self._get_type_from_arg(instruction.find("arg2")).name + " and " + self._get_type_from_arg(instruction.find("arg3")).name)
            exit(53)


    def _mul(self, instruction):
        if (self._get_type_from_arg(instruction.find("arg2")) == var_type.none_type or self._get_type_from_arg(instruction.find("arg3")) == var_type.none_type):
            sys.stderr.write("Varriable is unset")
            exit(56)

        if (self._get_type_from_arg(instruction.find("arg2")) == var_type.int_type and self._get_type_from_arg(instruction.find("arg3")) == var_type.int_type):
            self._set_var_in_frame(instruction.find("arg1").text, self.tryInt(self._get_value_from_arg(instruction.find("arg2"))) * self.tryInt(self._get_value_from_arg(instruction.find("arg3"))),var_type.int_type)
        elif (self._get_type_from_arg(instruction.find("arg2")) == var_type.float_type and self._get_type_from_arg(instruction.find("arg3")) == var_type.float_type):
            self._set_var_in_frame(instruction.find("arg1").text, self.tryFloat(self._get_value_from_arg(instruction.find("arg2"))) * self.tryFloat(self._get_value_from_arg(instruction.find("arg3"))),var_type.float_type)
        else:
            sys.stderr.write("Invalid types: " + self._get_type_from_arg(instruction.find("arg2")).name + " and " + self._get_type_from_arg(instruction.find("arg3")).name)
            exit(53)

    def _sub(self, instruction):
        if (self._get_type_from_arg(instruction.find("arg2")) == var_type.none_type or self._get_type_from_arg(instruction.find("arg3")) == var_type.none_type):
            sys.stderr.write("Varriable is unset")
            exit(56)

        if (self._get_type_from_arg(instruction.find("arg2")) == var_type.int_type and self._get_type_from_arg(instruction.find("arg3")) == var_type.int_type):
            self._set_var_in_frame(instruction.find("arg1").text, self.tryInt(self._get_value_from_arg(instruction.find("arg2"))) - self.tryInt(self._get_value_from_arg(instruction.find("arg3"))),var_type.int_type)
        elif (self._get_type_from_arg(instruction.find("arg2")) == var_type.float_type and self._get_type_from_arg(instruction.find("arg3")) == var_type.float_type):
            self._set_var_in_frame(instruction.find("arg1").text, self.tryFloat(self._get_value_from_arg(instruction.find("arg2"))) - self.tryFloat(self._get_value_from_arg(instruction.find("arg3"))),var_type.float_type)
        else:
            sys.stderr.write("Invalid types: " + self._get_type_from_arg(instruction.find("arg2")).name + " and " + self._get_type_from_arg(instruction.find("arg3")).name)
            exit(53)

    def _idiv(self, instruction):
        if (self._get_type_from_arg(instruction.find("arg2")) == var_type.none_type or self._get_type_from_arg(instruction.find("arg3")) == var_type.none_type):
            sys.stderr.write("Varriable is unset")
            exit(56)

        if (self._get_type_from_arg(instruction.find("arg2")) == var_type.int_type and self._get_type_from_arg(instruction.find("arg3")) == var_type.int_type):
            if (self.tryInt(self._get_value_from_arg(instruction.find("arg3"))) == 0):
                sys.stderr.write("Division by zero")
                exit(57)
            self._set_var_in_frame(instruction.find("arg1").text, self.tryInt(self._get_value_from_arg(instruction.find("arg2"))) // self.tryInt(self._get_value_from_arg(instruction.find("arg3"))),var_type.int_type)
        else:
            sys.stderr.write("Invalid types: " + self._get_type_from_arg(instruction.find("arg2")).name + " and " + self._get_type_from_arg(instruction.find("arg3")).name)
            exit(53)

    def _div(self, instruction):
        if (self._get_type_from_arg(instruction.find("arg2")) == var_type.none_type or self._get_type_from_arg(instruction.find("arg3")) == var_type.none_type):
            sys.stderr.write("Varriable is unset")
            exit(56)

        if (self._get_type_from_arg(instruction.find("arg2")) == var_type.int_type and self._get_type_from_arg(instruction.find("arg3")) == var_type.int_type):
            if (self.tryInt(self._get_value_from_arg(instruction.find("arg3"))) == 0):
                sys.stderr.write("Division by zero")
                exit(57)
            self._set_var_in_frame(instruction.find("arg1").text, self.tryInt(self._get_value_from_arg(instruction.find("arg2"))) / self.tryInt(self._get_value_from_arg(instruction.find("arg3"))),var_type.float_type)
        elif (self._get_type_from_arg(instruction.find("arg2")) == var_type.float_type and self._get_type_from_arg(instruction.find("arg3")) == var_type.float_type):
            if (self.tryFloat(self._get_value_from_arg(instruction.find("arg3"))) == 0):
                sys.stderr.write("Division by zero")
                exit(57)
            self._set_var_in_frame(instruction.find("arg1").text, self.tryFloat(self._get_value_from_arg(instruction.find("arg2"))) / self.tryFloat(self._get_value_from_arg(instruction.find("arg3"))),var_type.float_type)
        else:
            sys.stderr.write("Invalid types: " + self._get_type_from_arg(instruction.find("arg2")).name + " and " + self._get_type_from_arg(instruction.find("arg3")).name)
            exit(53)

    def _type(self, instruction):

        match self._get_type_from_arg(instruction.find("arg2")):
            case var_type.int_type:
                self._set_var_in_frame(instruction.find("arg1").text, "int", var_type.string_type)
            case var_type.float_type:
                self._set_var_in_frame(instruction.find("arg1").text, "float", var_type.string_type)
            case var_type.bool_type:
                self._set_var_in_frame(instruction.find("arg1").text, "bool", var_type.string_type)
            case var_type.string_type:
                self._set_var_in_frame(instruction.find("arg1").text, "string", var_type.string_type)
            case var_type.nil_type:
                self._set_var_in_frame(instruction.find("arg1").text, "nil", var_type.string_type)
            case var_type.none_type:
                self._set_var_in_frame(instruction.find("arg1").text, "", var_type.string_type)
    def _exit(self, instruction):

        if (self._get_type_from_arg(instruction.find("arg1")) == var_type.none_type):
            sys.stderr.write("Varriable is unset")
            exit(56)
        elif (self._get_type_from_arg(instruction.find("arg1")) != var_type.int_type):
            sys.stderr.write("Invalid type")
            exit(53)
        elif(self.tryInt(self._get_value_from_arg(instruction.find("arg1"))) < 0 or self.tryInt(self._get_value_from_arg(instruction.find("arg1"))) > 49):
            sys.stderr.write("Invalid number")
            exit(57)
        exit(self._get_value_from_arg(instruction.find("arg1")))

    def _lt(self,instruction):
        if (self._get_type_from_arg(instruction.find("arg2")) == var_type.none_type or self._get_type_from_arg(instruction.find("arg3")) == var_type.none_type):
            sys.stderr.write("Varriable is unset")
            exit(56)

        if(self._get_type_from_arg(instruction.find("arg2")) == var_type.nil_type and self._get_type_from_arg(instruction.find("arg2")) == self._get_type_from_arg(instruction.find("arg3"))):
            sys.stderr.write("Nil is not supported for comparison\n")
            exit(53)

        if(self._get_type_from_arg(instruction.find("arg3")) != self._get_type_from_arg(instruction.find("arg2"))):
            sys.stderr.write("Cant compere two different types: " + self._get_type_from_arg(instruction.find("arg2")).name + " and " + self._get_type_from_arg(instruction.find("arg3")).name)
            exit(53)

        self._set_var_in_frame(instruction.find("arg1").text, self._get_value_from_arg(instruction.find("arg2")) < self._get_value_from_arg(instruction.find("arg3")),var_type.bool_type)


    def _gt(self,instruction):
        if (self._get_type_from_arg(instruction.find("arg2")) == var_type.none_type or self._get_type_from_arg(instruction.find("arg3")) == var_type.none_type):
            sys.stderr.write("Varriable is unset")
            exit(56)


        if(self._get_type_from_arg(instruction.find("arg2")) == var_type.nil_type and self._get_type_from_arg(instruction.find("arg2")) == self._get_type_from_arg(instruction.find("arg3"))):
            sys.stderr.write("Nil is not supported for comparison\n")
            exit(53)

        if(self._get_type_from_arg(instruction.find("arg3")) != self._get_type_from_arg(instruction.find("arg2"))):
            sys.stderr.write("Cant compere two different types: " + self._get_type_from_arg(instruction.find("arg2")).name + " and " + self._get_type_from_arg(instruction.find("arg3")).name)
            exit(53)

        self._set_var_in_frame(instruction.find("arg1").text, self._get_value_from_arg(instruction.find("arg2")) > self._get_value_from_arg(instruction.find("arg3")),var_type.bool_type)

    def _eq(self,instruction):
        if (self._get_type_from_arg(instruction.find("arg2")) == var_type.none_type or self._get_type_from_arg(instruction.find("arg3")) == var_type.none_type):
            sys.stderr.write("Varriable is unset")
            exit(56)

        self._set_var_in_frame(instruction.find("arg1").text, self._eq_vars(instruction.find("arg2"),instruction.find("arg3")),var_type.bool_type)


    def _and(self,instruction):
        if (self._get_type_from_arg(instruction.find("arg2")) == var_type.none_type or self._get_type_from_arg(instruction.find("arg3")) == var_type.none_type):
            sys.stderr.write("Varriable is unset")
            exit(56)


        var1 = self._get_value_from_arg(instruction.find("arg2"))
        var2 = self._get_value_from_arg(instruction.find("arg3"))
        var1type = self._get_type_from_arg(instruction.find("arg2"))
        var2type = self._get_type_from_arg(instruction.find("arg3"))

        if (var1type != var_type.bool_type or var2type != var_type.bool_type):
            sys.stderr.write("Invalid type for and")
            exit(53)
        self._set_var_in_frame(instruction.find("arg1").text, var1 and var2, var_type.bool_type)

    def _or(self,instruction):
        if (self._get_type_from_arg(instruction.find("arg2")) == var_type.none_type or self._get_type_from_arg(instruction.find("arg3")) == var_type.none_type):
            sys.stderr.write("Varriable is unset")
            exit(56)


        var1 = self._get_value_from_arg(instruction.find("arg2"))
        var2 = self._get_value_from_arg(instruction.find("arg3"))
        var1type = self._get_type_from_arg(instruction.find("arg2"))
        var2type = self._get_type_from_arg(instruction.find("arg3"))

        if (var1type != var_type.bool_type or var2type != var_type.bool_type):
            sys.stderr.write("Invalid type for or")
            exit(53)
        self._set_var_in_frame(instruction.find("arg1").text, var1 or var2, var_type.bool_type)

    def _not(self,instruction):
        if (self._get_type_from_arg(instruction.find("arg2")) == var_type.none_type):
            sys.stderr.write("Varriable is unset")
            exit(56)

        if (self._get_type_from_arg(instruction.find("arg2")) == var_type.none_type):
            sys.stderr.write("Varriable is unset")
            exit(56)

        var1 = self._get_value_from_arg(instruction.find("arg2"))
        var1type = self._get_type_from_arg(instruction.find("arg2"))

        if (var1type != var_type.bool_type):
            sys.stderr.write("Invalid type for not")
            exit(53)
        self._set_var_in_frame(instruction.find("arg1").text, not var1, var_type.bool_type)

    def _int2char(self,instruction):
        if (self._get_type_from_arg(instruction.find("arg2")) == var_type.none_type):
            sys.stderr.write("Varriable is unset")
            exit(56)

        if(self._get_type_from_arg(instruction.find("arg2")) != var_type.int_type):
            sys.stderr.write("Invalid number")
            exit(53)

        if(not (self._get_value_from_arg(instruction.find("arg2")) >= 0 and self._get_value_from_arg(instruction.find("arg2")) <= 0x10ffff)):
            sys.stderr.write("Invalid number")
            exit(58)

        self._set_var_in_frame(instruction.find("arg1").text, chr(self._get_value_from_arg(instruction.find("arg2"))), var_type.string_type)


    def _stri2int(self,instruction):
        if (self._get_type_from_arg(instruction.find("arg2")) == var_type.none_type or self._get_type_from_arg(instruction.find("arg3")) == var_type.none_type):
            sys.stderr.write("Varriable is unset")
            exit(56)


        if(self._get_type_from_arg(instruction.find("arg2")) != var_type.string_type):
            sys.stderr.write("varriable must be string")
            exit(53)

        if(self._get_type_from_arg(instruction.find("arg3")) != var_type.int_type):
            sys.stderr.write("varriable must be int")
            exit(53)

        if(not (self._get_value_from_arg(instruction.find("arg3")) >= 0 and self._get_value_from_arg(instruction.find("arg3")) < len(self._get_value_from_arg(instruction.find("arg2"))))):
            sys.stderr.write("Invalid number")
            exit(58)

        self._set_var_in_frame(instruction.find("arg1").text, ord(self._get_value_from_arg(instruction.find("arg2"))[self._get_value_from_arg(instruction.find("arg3"))]), var_type.int_type)

    def _concat(self,instruction):
        if (self._get_type_from_arg(instruction.find("arg2")) == var_type.none_type or self._get_type_from_arg(instruction.find("arg3")) == var_type.none_type):
            sys.stderr.write("Varriable is unset")
            exit(56)


        if (self._get_type_from_arg(instruction.find("arg2")) == var_type.none_type or self._get_type_from_arg(instruction.find("arg3")) == var_type.none_type):
            sys.stderr.write("Varriable is unset")
            exit(56)

        if (not (self._get_type_from_arg(instruction.find("arg2")) == var_type.string_type and self._get_type_from_arg(instruction.find("arg3")) == var_type.string_type)):
            sys.stderr.write("Invalid type for concat")
            exit(53)
        self._set_var_in_frame(instruction.find("arg1").text, self._get_value_from_arg(instruction.find("arg2")) + self._get_value_from_arg(instruction.find("arg3")), var_type.string_type)

    def _strlen(self,instruction):
        if (self._get_type_from_arg(instruction.find("arg2")) == var_type.none_type):
            sys.stderr.write("Varriable is unset")
            exit(56)


        if (self._get_type_from_arg(instruction.find("arg2")) != var_type.string_type):
            sys.stderr.write("varriable must be string")
            exit(53)
        self._set_var_in_frame(instruction.find("arg1").text, len(self._get_value_from_arg(instruction.find("arg2"))), var_type.int_type)

    def _getchar(self,instruction):
        if (self._get_type_from_arg(instruction.find("arg2")) == var_type.none_type or self._get_type_from_arg(instruction.find("arg3")) == var_type.none_type):
            sys.stderr.write("Varriable is unset")
            exit(56)


        if (self._get_type_from_arg(instruction.find("arg2")) != var_type.string_type):
            sys.stderr.write("varriable must be string")
            exit(53)

        if (self._get_type_from_arg(instruction.find("arg3")) != var_type.int_type):
            sys.stderr.write("varriable must be int")
            exit(53)

        if (not (self._get_value_from_arg(instruction.find("arg3")) >= 0 and self._get_value_from_arg(instruction.find("arg3")) < len(self._get_value_from_arg(instruction.find("arg2"))))):
            sys.stderr.write("Invalid number")
            exit(58)

        self._set_var_in_frame(instruction.find("arg1").text, self._get_value_from_arg(instruction.find("arg2"))[self._get_value_from_arg(instruction.find("arg3"))], var_type.string_type)

    def _setchar(self,instruction):
        if (self._get_type_from_arg(instruction.find("arg1")) == var_type.none_type or self._get_type_from_arg(instruction.find("arg2")) == var_type.none_type or self._get_type_from_arg(instruction.find("arg3")) == var_type.none_type):
            sys.stderr.write("Varriable is unset")
            exit(56)

        if (self._get_type_from_arg(instruction.find("arg1")) != var_type.string_type):
            sys.stderr.write("varriable must be string")
            exit(53)

        if (self._get_type_from_arg(instruction.find("arg2")) != var_type.int_type):
            sys.stderr.write("varriable must be int")
            exit(53)

        if (self._get_type_from_arg(instruction.find("arg3")) != var_type.string_type):
            sys.stderr.write("varriable must be string")
            exit(53)

        if (not (self._get_value_from_arg(instruction.find("arg2")) >= 0 and self._get_value_from_arg(instruction.find("arg2")) < len(self._get_value_from_arg(instruction.find("arg1"))))):
            sys.stderr.write("Invalid number")
            exit(58)

        if (not( len(self._get_value_from_arg(instruction.find("arg3"))) >0)):
            sys.stderr.write("Invalid string")
            exit(58)


        tmp = list(self._get_value_from_arg(instruction.find("arg1")))
        tmp[self._get_value_from_arg(instruction.find("arg2"))] = self._get_value_from_arg(instruction.find("arg3"))[0]
        self._set_var_in_frame(instruction.find("arg1").text, "".join(tmp), var_type.string_type)


#____________________________float_____________________________________

    def _float2int(self, instruction):
        if (self._get_type_from_arg(instruction.find("arg2")) == var_type.none_type):
            sys.stderr.write("Varriable is unset")
            exit(56)

        if (self._get_type_from_arg(instruction.find("arg2")) != var_type.float_type):
            sys.stderr.write("Invalid type for float2int")
            exit(53)

        self._set_var_in_frame(instruction.find("arg1").text, self.tryInt(self._get_value_from_arg(instruction.find("arg2"))), var_type.int_type)

    def _int2float(self, instruction):
        if (self._get_type_from_arg(instruction.find("arg2")) == var_type.none_type):
            sys.stderr.write("Varriable is unset")
            exit(56)

        if (self._get_type_from_arg(instruction.find("arg2")) != var_type.int_type):
            sys.stderr.write("Invalid type for int2float")
            exit(53)

        self._set_var_in_frame(instruction.find("arg1").text, self.tryFloat(self._get_value_from_arg(instruction.find("arg2"))), var_type.float_type)

#______________________________________________________stack______________________________________________________
    def _pushs(self, instruction):
        if (self._get_type_from_arg(instruction.find("arg1")) == var_type.none_type):
            sys.stderr.write("Varriable is unset")
            exit(56)
        self._stack.push(self._get_value_from_arg(instruction.find("arg1")), self._get_type_from_arg(instruction.find("arg1")))


    def _pops(self, instruction):
        if(len(self._stack)==0):
            sys.stderr.write("Stack is empty\n")
            exit(56)
        tmp_var =   self._stack.pop()
        self._set_var_in_frame(instruction.find("arg1").text,tmp_var[0], tmp_var[1])

    def _adds(self, instruction):
        if(len(self._stack)<2):
            sys.stderr.write("Stack is empty\n")
            exit(56)
        tmp_var1 =   self._stack.pop()
        tmp_var2 =   self._stack.pop()
        if (tmp_var1[1] == var_type.int_type and tmp_var2[1] == var_type.int_type):
            self._stack.push(tmp_var1[0] + tmp_var2[0], var_type.int_type)
        elif (tmp_var1[1] == var_type.float_type and tmp_var2[1] == var_type.float_type):
            self._stack.push(tmp_var1[0] + tmp_var2[0], var_type.float_type)
        else:
            sys.stderr.write("Invalid types\n")
            exit(53)


    def _subs(self, instruction):
        if(len(self._stack)<2):
            sys.stderr.write("Stack is empty\n")
            exit(56)
        tmp_var1 =   self._stack.pop()
        tmp_var2 =   self._stack.pop()
        if (tmp_var1[1] == var_type.int_type and tmp_var2[1] == var_type.int_type):
            self._stack.push(tmp_var2[0] - tmp_var1[0], var_type.int_type)
        elif (tmp_var1[1] == var_type.float_type and tmp_var2[1] == var_type.float_type):
            self._stack.push(tmp_var2[0] - tmp_var1[0], var_type.float_type)
        else:
            sys.stderr.write("Invalid types\n")
            exit(53)

    def _muls(self, instruction):
        if(len(self._stack)<2):
            sys.stderr.write("Stack is empty\n")
            exit(56)
        tmp_var1 =   self._stack.pop()
        tmp_var2 =   self._stack.pop()
        if (tmp_var1[1] == var_type.int_type and tmp_var2[1] == var_type.int_type):
            self._stack.push(tmp_var1[0] * tmp_var2[0], var_type.int_type)
        elif (tmp_var1[1] == var_type.float_type and tmp_var2[1] == var_type.float_type):
            self._stack.push(tmp_var1[0] * tmp_var2[0], var_type.float_type)
        else:
            sys.stderr.write("Invalid types\n")
            exit(53)

    def _idivs(self, instruction):
        if(len(self._stack)<2):
            sys.stderr.write("Stack is empty\n")
            exit(56)
        tmp_var1 =   self._stack.pop()
        tmp_var2 =   self._stack.pop()
        if(tmp_var1[0] == 0):
            sys.stderr.write("Dividing by zero\n")
            exit(57)

        if (tmp_var1[1] == var_type.int_type and tmp_var2[1] == var_type.int_type):
            self._stack.push(tmp_var2[0] // tmp_var1[0], var_type.int_type)
        elif (tmp_var1[1] == var_type.float_type and tmp_var2[1] == var_type.float_type):
            self._stack.push(tmp_var2[0] // tmp_var1[0], var_type.float_type)
        else:
            sys.stderr.write("Invalid types\n")
            exit(53)

    def _divs(self, instruction):
        if(len(self._stack)<2):
            sys.stderr.write("Stack is empty\n")
            exit(56)
        tmp_var1 =   self._stack.pop()
        tmp_var2 =   self._stack.pop()
        if(tmp_var2[0] == 0):
            sys.stderr.write("Dividing by zero\n")
            exit(57)

        if (tmp_var1[1] == var_type.int_type and tmp_var2[1] == var_type.int_type):
            self._stack.push(tmp_var1[0] / tmp_var2[0], var_type.int_type)
        elif (tmp_var1[1] == var_type.float_type and tmp_var2[1] == var_type.float_type):
            self._stack.push(tmp_var1[0] / tmp_var2[0], var_type.float_type)
        else:
            sys.stderr.write("Invalid types\n")
            exit(53)

    def _lts(self, instruction):
        if(len(self._stack)<2):
            sys.stderr.write("Stack is empty\n")
            exit(56)
        tmp_var1 =   self._stack.pop()
        tmp_var2 =   self._stack.pop()

        if (tmp_var1[1] == var_type.nil_type or tmp_var2[1] == var_type.nil_type):
            sys.stderr.write("Nil is not supported for comparison\n")
            exit(53)
        if ((tmp_var1[1] == var_type.string_type and (tmp_var2[1] != var_type.string_type)) or (tmp_var2[1] == var_type.string_type and (tmp_var1[1] != var_type.string_type))):
            sys.stderr.write("String can be compared only with string\n")
            exit(53)

        self._stack.push(tmp_var1[1] == tmp_var2[1] and tmp_var1[0] > tmp_var2[0], var_type.bool_type)


    def _gts(self, instruction):
        if(len(self._stack)<2):
            sys.stderr.write("Stack is empty\n")
            exit(56)
        tmp_var1 =   self._stack.pop()
        tmp_var2 =   self._stack.pop()
        if (tmp_var1[1] == var_type.nil_type or tmp_var2[1] == var_type.nil_type):
            sys.stderr.write("Nil is not supported for comparison\n")
            exit(53)
        if ((tmp_var1[1] == var_type.string_type and (tmp_var2[1] != var_type.string_type)) or (tmp_var2[1] == var_type.string_type and (tmp_var1[1] != var_type.string_type))):
            sys.stderr.write("String can be compared only with string\n")
            exit(53)

        self._stack.push(tmp_var1[1] == tmp_var2[1] and tmp_var1[0] < tmp_var2[0], var_type.bool_type)


    def _eqs(self, instruction):
        if(len(self._stack)<2):
            sys.stderr.write("Stack is empty\n")
            exit(56)
        tmp_var1 =   self._stack.pop()
        tmp_var2 =   self._stack.pop()
        self._stack.push(self._eq_vars_stack(tmp_var1,tmp_var2), var_type.bool_type)


    def _ands(self, instruction):
        if (len(self._stack) < 2):
            sys.stderr.write("Stack is empty\n")
            exit(56)
        tmp_var1 = self._stack.pop()
        tmp_var2 = self._stack.pop()
        if (tmp_var1[1] != var_type.bool_type or tmp_var2[1] != var_type.bool_type):
            sys.stderr.write("Invalid type for and")
            exit(53)

        self._stack.push(tmp_var1[0] and tmp_var2[0], var_type.bool_type)

    def _ors(self, instruction):
        if (len(self._stack) < 2):
            sys.stderr.write("Stack is empty\n")
            exit(56)
        tmp_var1 = self._stack.pop()
        tmp_var2 = self._stack.pop()
        if (tmp_var1[1] != var_type.bool_type or tmp_var2[1] != var_type.bool_type):
            sys.stderr.write("Invalid type for or\n")
            exit(53)

        self._stack.push(tmp_var1[0] or tmp_var2[0], var_type.bool_type)

    def _nots(self, instruction):
        if (len(self._stack) < 1):
            sys.stderr.write("Stack is empty\n")
            exit(56)
        tmp_var1 = self._stack.pop()
        if (tmp_var1[1] != var_type.bool_type):
            sys.stderr.write("Invalid type for not\n")
            exit(53)

        self._stack.push(not tmp_var1[0], var_type.bool_type)

    def _int2chars(self, instruction):
        if (len(self._stack) < 1):
            sys.stderr.write("Stack is empty\n")
            exit(56)
        tmp_var1 = self._stack.pop()
        if (tmp_var1[1] != var_type.int_type):
            sys.stderr.write("Invalid type for int2char\n")
            exit(53)

        if (tmp_var1[0] < 0 or tmp_var1[0] > 0x10ffff):
            sys.stderr.write("Invalid number for int2char\n")
            exit(58)

        self._stack.push(chr(tmp_var1[0]), var_type.string_type)

    def _stri2ints(self, instruction):
        var2 = self._stack.pop()
        var1 = self._stack.pop()

        if (var1[1] == var_type.none_type or var2[1] == var_type.none_type):
            sys.stderr.write("Varriable is unset\n")
            exit(56)

        if(var1[1] != var_type.string_type):
            sys.stderr.write("varriable must be string\n")
            exit(53)

        if(var2[1] != var_type.int_type):
            sys.stderr.write("varriable must be int\n")
            exit(53)

        if(not (var2[0] >= 0 and var2[0] < len(var1[0]))):
            sys.stderr.write("Invalid number\n")
            exit(58)

        self._stack.push(ord(var1[0][var2[0]]), var_type.int_type)

    def _jumpifeqs(self, instruction):
        if(len(self._stack)<2):
            sys.stderr.write("Stack is empty\n")
            exit(56)
        tmp_var1 =   self._stack.pop()
        tmp_var2 =   self._stack.pop()
        if (self._eq_vars_stack(tmp_var1,tmp_var2)):
            self._instruction_pointer = int(self._framing.get_label_order(instruction.find("arg1").text))

    def _jumpifneqs(self, instruction):
        if(len(self._stack)<2):
            sys.stderr.write("Stack is empty\n")
            exit(56)
        tmp_var1 =   self._stack.pop()
        tmp_var2 =   self._stack.pop()
        if (not self._eq_vars_stack(tmp_var1,tmp_var2)):
            self._instruction_pointer = int(self._framing.get_label_order(instruction.find("arg1").text))

#____________________________stack/float_____________________________________

    def _float2ints(self, instruction):
        if(len(self._stack)<1):
            sys.stderr.write("Stack is empty\n")
            exit(56)
        tmp_var1 =   self._stack.pop()
        if (tmp_var1[1] != var_type.float_type):
            sys.stderr.write("Invalid type for float2int\n")
            exit(53)
        self._stack.push(self.tryInt(tmp_var1[0]), var_type.int_type)

    def _int2floats(self, instruction):
        if(len(self._stack)<1):
            sys.stderr.write("Stack is empty\n")
            exit(56)
        tmp_var1 =   self._stack.pop()
        if (tmp_var1[1] != var_type.int_type):
            sys.stderr.write("Invalid type for int2float\n")
            exit(53)
        self._stack.push(self.tryFloat(tmp_var1[0]), var_type.float_type)




def main():

    sourceFile =""
    inputFile = ""

    parser = argparse.ArgumentParser(description='interpret of IPPcode23')
    parser.add_argument('--source', required=False,dest='sourceFile' ,
                    help='input file with XML representation of source code of IPPcode23')
    parser.add_argument('--input', required=False,dest='inputFile' ,
                    help='file with inputs for the actual interpretation of the specified source code')

    args = parser.parse_args()

    if args.sourceFile is None and args.inputFile is None:
        sys.stderr.write("You have to specify either source file or input file")
        exit(10)

    if args.sourceFile is not None:
        if not os.path.isfile(args.sourceFile):
            sys.stderr.write("Source file does not exist")
            exit(11)

        sourceFile = args.sourceFile
    else:
        sourceFile = sys.stdin

    if args.inputFile is not None:
        if not os.path.isfile(args.inputFile):
            sys.stderr.write("Input file does not exist")
            exit(11)

        inputFile = open(args.inputFile, "r")
    else:
        inputFile = sys.stdin


    if inputFile is not None:
        sys.stdin = inputFile


    inter = interpret()
    inter.interpret_code(sourceFile) #"write_test2.out"


if __name__ == "__main__":
    main()
