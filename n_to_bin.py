"""N-ary to binary constraint compiler.

COMP3620/6320 Artificial Intelligence
The Australian National University
Authors: COMP-3620 team
Date:    2022

Student Details
---------------
Student Name: Zhiyuan Hou
Student Number: U7709316
Date: 24/4/2024
"""
import argparse
import os
import sys
from typing import Dict, List, Set, Tuple


def process_command_line_arguments() -> argparse.Namespace:
    """Parse the command line arguments and return an object with attributes
    containing the parsed arguments or their default values.

    Returns
    -------
    args : an argparse.Namespace object
        This object will have two attributes:
            - input: a string with the path of the input file specified via
            the command line.
            - output: a string with the path of the file where the binarised
            CSP is to be found.

    """
    parser = argparse.ArgumentParser()

    parser.add_argument("-i", "--input", dest="input", metavar="INPUT",
                        type=str, help="Input file with an n-ary CSP (MANDATORY)")
    parser.add_argument("-o", "--output", dest="output", metavar="OUTPUT",
                        default='binarised.csp',
                        help="File to write the binarised CSP (default: %(default)s)")

    args = parser.parse_args()
    if args.input is None:
        raise SystemExit("Error: No input file was specified.")

    if not os.path.exists(args.input):
        raise SystemExit(
            "Error: Input file '{}' does not exist".format(args.input))

    return args


def main():
    args = process_command_line_arguments()
    input_path = args.input
    output_path = args.output
    variables, constraints = parse_nary_file(input_path)
    NewVariable = {}
    NewVariableCotains= {}
    NewConstraints = {}
    #for constraint in constraints:
    for constraint in sorted(constraints, key=lambda constraint : len(constraint[0])):
        NewVariableName = ",".join(constraint[0])
        #NewVariableName = constraint[0]
        if NewVariableName in NewVariable:
            Raname = True
            while Raname:
                NewVariableName+="*"
                if NewVariableName not in NewVariable:
                    Raname = False
        NewVariable[NewVariableName] = constraint[1]
        NewVariableCotains[NewVariableName] =constraint[0]
    for variable in variables:
        newli = []
        for value in variables[variable]:
            newli.append((value,))
        NewVariable[variable] = newli
        NewVariableCotains[variable] = (variable,)

    #print(NewVariableCotains)
    ForwardIndex = 0
    BackwardIndex = 1
    #if len(NewVariable)>1:
    for V1 in NewVariable:
        #if V1 in variables:
            #continue
        for V2 in NewVariable:
            #if V2 in variables:
                #continue
    #while ForwardIndex<len(NewVariable)-1:
        #while BackwardIndex<len(NewVariable):
            #BackwardIndex+=1
            #V1 = NewVariable[ForwardIndex]
            #V2 = NewVariable[BackwardIndex]
            if (V2, V1) in NewConstraints:
                continue
            if V1 != V2:
                Position = []
                Contains = []
                i = 0
                while i < len(NewVariableCotains[V1]):
                    j = 0
                    while j < len(NewVariableCotains[V2]):
                        if NewVariableCotains[V1][i] == NewVariableCotains[V2][j]:
                            Position.append((i, j, NewVariableCotains[V1][i]))
                        j += 1
                    i += 1
                if len(Position)>0:
                    #print(Position)
                    NewConstraints[(V1, V2)] = []
                    # Find Allowed Value
                    for NewValueV1 in NewVariable[V1]:
                        for NewValueV2 in NewVariable[V2]:
                            Test = True
                            for testIndex in Position:
                                values1 = NewValueV1[testIndex[0]]
                                values2 = NewValueV2[testIndex[1]]
                                for i in range(len(values1)):
                                    if values1[i]!=values2[i]:
                                        Test = False
                                        break
                                #if NewValueV1[testIndex[0]] != NewValueV2[testIndex[1]]:
                                #    Test = False
                                #    break
                            if Test:
                                NewConstraints[(V1, V2)].append((NewValueV1,NewValueV2))
                                #NewConstraints[(V1, V2)].append("("+str(NewValueV1).replace(" ","")+","+str(NewValueV2).replace(" ","")+")")
                    #if not NewConstraints[(V1,v2)]
            #ForwardIndex+=1
            #BackwardIndex = ForwardIndex+1
    with open(output_path, 'w') as file:
        for variable in NewVariable:
            file.write("var "+variable+" :")
            domain=""
            for value in NewVariable[variable]:
                domain+=" "
                domain+= str(value).replace(" ","")
            file.write(domain+"\n")
        if NewConstraints:
            for con in NewConstraints:
                file.write("con "+" ".join(con))
                v = ""
                for value in NewConstraints[con]:
                    v += " :"
                    for vs in value:
                        v+=" "
                        v+=str(vs).replace(" ","")
                    #v += str(value).replace(" ","")
                if not NewConstraints[con]:
                    v +=" :"
                file.write(v+"\n")
        #file.write(str(NewVariableCotains)+"\n")
        #file.write(str(constraints)+"\n")
        #file.write(str(NewVariableCotains))
        file.close()









# -----------------------------------------------------------------------------
# You might like to use the helper functions below. Feel free to modify these
# functions to suit your needs.
# -----------------------------------------------------------------------------


def parse_nary_file(file_name: str):
    """Parse an n-ary CSP file.

    Parameters
    ----------
    file_name : str
        The path to the n-ary CSP file.

    Returns
    -------
    variables : Dict[str, Set[str]]
        A dictionary mapping variable names to their domains. Each domain is
        represented by a set of values.

    constraints : List[Tuple[Tuple[str, ...], List[Tuple[str, ...]]]]
        A list of constraints. Each constraint is a tuple with two elements:
            1) The first element is the tuple of the variables involved in the
               constraint, e.g. ('x', 'y', 'z').

            2) The second element is the list of values those variables are
               allowed to take, e.g. [('0', '0', '0'), ('0', '1', '1')].

    """
    variables: Dict[str, Set[str]] = {}
    constraints: List[Tuple[Tuple[str, ...], List[Tuple[str, ...]]]] = []

    with open(file_name, "r") as file:
        for line in file:
            if line.startswith('var'):
                var_names, domain = line[3:].split(':')
                domain_set = set(domain.split())
                for v in var_names.split():
                    variables[v] = domain_set

            elif line.startswith('con'):
                content = line[3:].split(':')
                vs = tuple(content[0].split())
                values = [tuple(v.split()) for v in content[1:]]
                constraints.append((vs, values))

    return variables, constraints


if __name__ == '__main__':
    main()
