"""Wumpus World.

COMP3620/6320 Artificial Intelligence
The Australian National University
Authors: COMP-3620 team
Date: 2022

Student Details
---------------
Student Name:Zhiyuan Hou
Student Number:U7709316
Date:29/04/2024
"""
import argparse
import os
import sys




def process_command_line_arguments() -> argparse.Namespace:
    """Parse the command line arguments and return an object with attributes
    containing the parsed arguments or their default values.
    """
    import json

    parser = argparse.ArgumentParser()

    parser.add_argument("-i", "--input", dest="input", metavar="INPUT",
                        type=str, help="Input file with the Wumpus World parameters and observations (MANDATORY)")
    parser.add_argument("-a", "--action", dest="action", metavar="ACTION",
                        type=str, choices=["north", "south", "east", "west"],
                        help="Action to be tested for safety (MANDATORY)")
    parser.add_argument("-o", "--output", dest="output", metavar="OUTPUT", default='wumpus_outputs',
                        help="Output folder (default: %(default)s)")

    args = parser.parse_args()
    if args.action is None:
        raise SystemExit("Error: No action was specified.")

    if args.input is None:
        raise SystemExit("Error: No input file was specified.")

    if not os.path.exists(args.input):
        raise SystemExit(
            "Error: Input file '{}' does not exist".format(args.input))

    try:
        with open(args.input) as instream:
            args.domain_and_observations = json.load(instream)
    except IOError:
        raise SystemExit("Error: could not open file {}".format(args.input))

    return args


def main():
    # Processes the arguments passed through the command line
    args = process_command_line_arguments()

    # The name of the action to test
    action = args.action

    # The path of the directory that will contain the generated CSP files
    output_path = args.output

    # The description of the Wumpus World features and sequence of observations
    # resulting from the agent actions.
    file_name = args.input.split("/")[-1][:-5]
    dao = args.domain_and_observations
    n_rows = dao["rows"]
    n_columns = dao["columns"]
    n_wumpuses = dao["wumpuses"]
    n_pits = dao["pits"]
    observations = dao["observations"]
    Variable = {}
    Positions = []
    Constraint = {}
    Bre=[]
    Ste=[]
    def findConstraints(n_rows, n_columns, Position, direc):
        Answer = []
        if direc == "north":
            for i in Position:
                if i[1] == n_rows:
                    Answer.append((i,(-1,-1)))
                else:
                    Answer.append((i,(i[0],i[1]+1)))
        elif direc == "south":
            for i in Position:
                if i[1] == 1:
                    Answer.append((i,(-1,-1)))
                else:
                    Answer.append((i,(i[0],i[1]-1)))
        elif direc == "east":
            for i in Position:
                if i[0] == n_columns:
                    Answer.append((i,(-1,-1)))
                else:
                    Answer.append((i,(i[0]+1,i[1])))
        else:
            for i in Position:
                if i[0] == 1:
                    Answer.append((i,(-1,-1)))
                else:
                    Answer.append((i,(i[0]-1,i[1])))
        return Answer
    for i in range(n_rows):
        for j in range(n_columns):
            Positions.append((j + 1, i + 1))
    for i in range(n_wumpuses):
        Variable["W"+str(i)] =[]
        Variable["SnorthW" + str(i)] = [(-1,-1)]
        Constraint[("W"+str(i),"SnorthW" + str(i))] = []
        Variable["SsouthW" + str(i)] = [(-1,-1)]
        Constraint[("W" + str(i), "SsouthW" + str(i))] = []
        Variable["SwestW" + str(i)] = [(-1,-1)]
        Constraint[("W" + str(i), "SwestW" + str(i))] = []
        Variable["SeastW" + str(i)] = [(-1,-1)]
        Constraint[("W" + str(i), "SeastW" + str(i))] = []
    for i in range(n_pits):
        Variable["P"+str(i)] =[]
        Variable["BnorthP" + str(i)] = [(-1,-1)]
        Constraint[("P" + str(i), "BnorthP" + str(i))] = []
        Variable["BsouthP" + str(i)] = [(-1,-1)]
        Constraint[("P" + str(i), "BsouthP" + str(i))] = []
        Variable["BwestP" + str(i)] = [(-1,-1)]
        Constraint[("P" + str(i), "BwestP" + str(i))] = []
        Variable["BeastP" + str(i)] = [(-1,-1)]
        Constraint[("P" + str(i), "BeastP" + str(i))] = []
    for pos in Positions:
        Move = False
        for safe in observations:
            if tuple(safe['location']) == pos:
                Move = True
                break
        if Move:
            continue
        else:
            for var in Variable:
                Variable[var].append(pos)
    for i in observations:
        if i['percepts']:
            for var in i['percepts']:
                if var =="Breeze":
                    if tuple(i['location']) not in Bre:
                        Bre.append(tuple(i['location']))
                    for vars in Variable:
                        if 'B' in vars:
                            if var not in Variable[vars]:
                                Variable[vars].append(tuple(i['location']))
                if var == "Stench":
                    if tuple(i['location']) not in Ste:
                        Ste.append(tuple(i['location']))
                    for vars in Variable:
                        if 'S' in vars:
                            if var not in Variable[vars]:
                                Variable[vars].append(tuple(i['location']))

    B = []
    S = []
    for Con in Constraint:
        if "north" in Con[1]:
            Constraint[Con] = findConstraints(n_rows,n_columns,Positions,"north")
        elif "south" in Con[1]:
            Constraint[Con] = findConstraints(n_rows, n_columns, Positions, "south")
        elif "west" in Con[1]:
            Constraint[Con] = findConstraints(n_rows, n_columns, Positions, "west")
        else:
            Constraint[Con] = findConstraints(n_rows, n_columns, Positions, "east")
        if 'B' in Con[1]:
            B.append(Con[1])
        if 'S' in Con[1]:
            S.append(Con[1])
    def combinations(coordinates, k):
        result = []
        current_combination = []
        def generate_combinations(start_index, remaining):
            if remaining == 0:
                result.append(tuple(current_combination))
                return
            for i in range(start_index, len(coordinates)):
                current_combination.append(coordinates[i])
                generate_combinations(i + 1, remaining - 1)
                current_combination.pop()

        generate_combinations(0, k)
        return result
    def ite(dir,position,max,now,list2,maxc,maxr):
        #N S W E sequence
        list = []
        if dir == "West":
            list.append((position[0]+1,position[1]+1))
            list.append((position[0]+1, position[1]-1))
            list.append(position)
            list.append((position[0] + 2, position[1]))
        elif dir == "East":
            list.append((position[0]-1,position[1]+1))
            list.append((position[0]-1, position[1]-1))
            list.append((position[0] - 2,position[1]))
            list.append(position)
        elif dir == "North":
            list.append(position)
            list.append((position[0], position[1]-2))
            list.append((position[0]-1, position[1]-1))
            list.append((position[0]+1, position[1]-1))
        else:
            list.append((position[0], position[1]+2))
            list.append(position)
            list.append((position[0]-1, position[1]+1))
            list.append((position[0]+1, position[1]+1))
        new_list=[]
        for n in list:
            if n[0]<1 or n[0]>maxc or n[1]<1 or n[1]>maxr:
                new_list.append((-1,-1))
            else:
                new_list.append(n)

        if max==now:
            for i in list2:
                if i not in new_list:
                    return None
        return new_list


    if Bre:
        num = 1
        inde = {}
        inde[Bre[0]] = num
        all_conbinations = combinations(list(range(0, len(Bre))),2)
        for i in all_conbinations:
            a = Bre[i[0]]
            b = Bre[i[1]]
            if abs(a[0]-b[0])==1 and abs(a[1]-b[1])==1:
                if a not in inde and b not in inde:
                    num+=1
                    inde[a] = num
                    inde[b] = num
                elif b not in inde:
                    inde[b] = inde[a]
                elif a not in inde:
                    inde[a] = inde[b]
            else:
                if a not in inde:
                    num+=1
                    inde[a] = num
                if b not in inde:
                    num+=1
                    inde[b] = num
        i=1
        while i <= num:
            Constraint[("BnorthP"+str(i-1),"BsouthP"+str(i-1),"BwestP"+str(i-1),"BeastP"+str(i-1))]=[]
            inputs = []
            for j in inde:
                if inde[j]==i:
                    inputs.append(j)
            for j in inputs:
                Mo = ["North", "South", "East", "West"]
                for m in Mo:
                    answer = ite(m, j,num,n_pits,inputs,n_columns,n_rows)
                    if answer!=None:
                        if tuple(answer) not in Constraint[("BnorthP" + str(i - 1), "BsouthP" + str(i - 1), "BwestP" + str(i - 1),
                                        "BeastP" + str(i - 1))]:
                            Constraint[("BnorthP" + str(i - 1), "BsouthP" + str(i - 1), "BwestP" + str(i - 1),
                                        "BeastP" + str(i - 1))].append(tuple(answer))
            i+=1
    if Ste:
        num = 1
        indes = {}
        indes[Ste[0]] = num
        all_conbinations = combinations(list(range(0, len(Ste))), 2)
        for i in all_conbinations:
            a = Ste[i[0]]
            b = Ste[i[1]]
            if abs(a[0] - b[0]) == 1 and abs(a[1] - b[1]) == 1:
                if a not in indes and b not in indes:
                    num += 1
                    indes[a] = num
                    indes[b] = num
                elif b not in indes:
                    indes[b] = indes[a]
                elif a not in indes:
                    indes[a] = indes[b]
            else:
                if a not in indes:
                    num += 1
                    indes[a] = num
                if b not in indes:
                    num += 1
                    indes[b] = num

        i = 1
        while i <= num:
            Constraint[
                ("SnorthW" + str(i - 1), "SsouthW" + str(i - 1), "SwestW" + str(i - 1), "SeastW" + str(i - 1))] = []
            inputs = []
            for j in indes:
                if indes[j] == i:
                    inputs.append(j)
            for j in inputs:
                Mo = ["North", "South", "East", "West"]
                for m in Mo:
                    answer = ite(m, j,num,n_wumpuses,inputs,n_columns,n_rows)
                    if answer!=None:
                        if tuple(answer) not in Constraint[("SnorthW" + str(i - 1), "SsouthW" + str(i - 1), "SwestW" + str(i - 1), "SeastW" + str(i - 1))]:
                            Constraint[("SnorthW" + str(i - 1), "SsouthW" + str(i - 1), "SwestW" + str(i - 1), "SeastW" + str(i - 1))].append(tuple(answer))
            i += 1

    Diff = []
    for i in range(n_wumpuses):
        Diff.append("W"+str(i))
    for i in range(n_pits):
        Diff.append("P"+str(i))
    def thisites(DomianW,DomianP,CurrentV,n_w,n_p,Storage,Goal,ab):
        if len(CurrentV)==n_w+n_p:
            if ab=='a' and Goal in CurrentV:
                Storage.append(tuple(CurrentV))
            elif ab=='b' and Goal not in CurrentV:
                Storage.append(tuple(CurrentV))
            return Storage
        if len(CurrentV)<n_w:
            for i in DomianW:
                thisNode = CurrentV.copy()
                if i not in CurrentV:
                    thisNode.append(i)
                    Storage = thisites(DomianW,DomianP,thisNode,n_w,n_p,Storage,Goal,ab)
        else:
            for i in DomianP:
                thisNode = CurrentV.copy()
                if i in CurrentV:
                    continue
                else:
                    thisNode.append(i)
                    Storage=thisites(DomianW,DomianP,thisNode,n_w,n_p,Storage,Goal,ab)
        return Storage


    csp=["a","b"]

    CurrentNode = observations[-1]['location']
    if action=='north':
        GoalPosition = (CurrentNode[0],CurrentNode[1]+1)
    elif action=='south':
        GoalPosition = (CurrentNode[0], CurrentNode[1]-1)
    elif action=='east':
        GoalPosition = (CurrentNode[0]+1, CurrentNode[1])
    else:
        GoalPosition = (CurrentNode[0]-1, CurrentNode[1])


    for a in csp:
        with open(output_path+"/"+file_name+"_"+action+"_"+a+".csp","w") as file:
            for Var in Variable:
                file.write("var "+str(Var)+" :")
                for val in Variable[Var]:
                    file.write(" "+str(val).replace(" ",""))
                file.write("\n")
            file.write("\n")
            #if a=="a":
            #    file.write("var "+str(tuple(GoalPosition))+" : P S\n")
            #else:
            #    file.write("var " + str(tuple(GoalPosition)) + " : O B S BS\n\n")
            if a=="b":
                Constraint[tuple(Diff)] = thisites(Variable["W0"].copy(), Variable["P0"].copy(), [], n_wumpuses, n_pits, [],GoalPosition,a)
            else:
                Constraint[tuple(Diff)] = thisites(Variable["W0"].copy(),
                                                   Variable["P0"].copy(), [], n_wumpuses, n_pits,
                                                   [],GoalPosition,a)
            for Cons in Constraint:
                file.write("con ")
                for Var in Cons:
                    file.write(" "+str(Var))
                for Value in Constraint[Cons]:
                    file.write(" :")
                    for Indv in Value:
                        file.write(" "+str(Indv).replace(" ",""))
                file.write("\n")
            file.close()



    # YOUR CODE HERE


if __name__ == '__main__':
    main()
