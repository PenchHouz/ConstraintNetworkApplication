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

    #from my CSP design:
    # my variable is Pit0, Pit1 .... , Pitn for n numbers of pits and W0,....,Wm for m numbers of wumpuses and also there centain directions feeling(such as SnorthW0 means Wumpuses0's Stench to north).
    # Domain is a set of possible position (x,y) for this variable



    Variable = {}
    Positions = []
    Constraint = {}
    Bre=[]
    Ste=[]
    # This function Build for finding Constraint from Resource and certain directions feeling
    def findConstraints(Position, direc):
        Answer = []
        if direc == "north":
            for i in Position:
                Answer.append((i,(i[0],i[1]+1)))
        elif direc == "south":
            for i in Position:
                Answer.append((i,(i[0],i[1]-1)))
        elif direc == "east":
            for i in Position:
                Answer.append((i,(i[0]+1,i[1])))
        else:
            for i in Position:
                Answer.append((i,(i[0]-1,i[1])))
        return Answer
    # recording all position
    for i in range(n_rows):
        for j in range(n_columns):
            Positions.append((j + 1, i + 1))
    # Build Variable
    for i in range(n_wumpuses):
        Variable["W"+str(i)] =[]
        Variable["SnorthW" + str(i)] = []
        Constraint[("W"+str(i),"SnorthW" + str(i))] = []
        Variable["SsouthW" + str(i)] = []
        Constraint[("W" + str(i), "SsouthW" + str(i))] = []
        Variable["SwestW" + str(i)] = []
        Constraint[("W" + str(i), "SwestW" + str(i))] = []
        Variable["SeastW" + str(i)] = []
        Constraint[("W" + str(i), "SeastW" + str(i))] = []
    for i in range(n_pits):
        Variable["P"+str(i)] =[]
        Variable["BnorthP" + str(i)] = []
        Constraint[("P" + str(i), "BnorthP" + str(i))] = []
        Variable["BsouthP" + str(i)] = []
        Constraint[("P" + str(i), "BsouthP" + str(i))] = []
        Variable["BwestP" + str(i)] = []
        Constraint[("P" + str(i), "BwestP" + str(i))] = []
        Variable["BeastP" + str(i)] = []
        Constraint[("P" + str(i), "BeastP" + str(i))] = []
    # add all unsearch position to all variables domain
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
    # feeling may out range for map, so add more position for feeling variable depend on directions
    for var in Variable:
        if "north" in var:
            for i in range(n_columns):
                Variable[var].append((i+1,n_rows+1))
        elif "south" in var:
            for i in range(n_columns):
                Variable[var].append((i+1,0))
        elif "west" in var:
            for i in range(n_rows):
                Variable[var].append((0,i+1))
        elif "east" in var:
            for i in range(n_rows):
                Variable[var].append((n_columns+1,i+1))
    # Remove impossible variable from domain and input possible variable for feeling variable depend on observations
    for i in observations:
        if i['percepts']:
            if len(i['percepts']) == 1:
                center = i['location']
                tes = []
                tes.append((center[0] - 1, center[1]))
                tes.append((center[0] + 1, center[1]))
                tes.append((center[0], center[1] + 1))
                tes.append((center[0], center[1] - 1))
                if i['percepts'][0]=="Breeze": # Means Wumpuse can not finding around this position
                    for varss in Variable:
                        if "north" not in varss and "south" not in varss and "east" not in varss and "west" not in varss and "W" in varss :
                            for j in tes:
                                if j in Variable[varss]:
                                    Variable[varss].remove(j)
                else:#Means Pit can not finding around this position
                    for varss in Variable:
                        if "north" not in varss and "south" not in varss and "east" not in varss and "west" not in varss and "P" in varss :
                            for j in tes:
                                if j in Variable[varss]:
                                    Variable[varss].remove(j)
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
        else:# Means Wumpuse and Pit can not finding around this position
            center = i['location']
            tes = []
            tes.append((center[0]-1,center[1]))
            tes.append((center[0]+1,center[1]))
            tes.append((center[0],center[1]+1))
            tes.append((center[0],center[1]-1))
            for var in Variable:
                if "north" not in var and "south" not in var and "east" not in var and "west" not in var:
                    for j in tes:
                        if j in Variable[var]:
                            Variable[var].remove(j)

    B = []
    S = []
    # Add constraint for feeling and resource
    for Con in Constraint:
        Centers = Variable[Con[0]]
        if "north" in Con[1]:
            Constraint[Con] = findConstraints(Centers,"north")
        elif "south" in Con[1]:
            Constraint[Con] = findConstraints(Centers, "south")
        elif "west" in Con[1]:
            Constraint[Con] = findConstraints(Centers, "west")
        else:
            Constraint[Con] = findConstraints(Centers, "east")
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
    # For Constraint when observe B or S, there must have perticular feeling sequence around this observed position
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
        if max==now:
            for i in list2:
                if i not in list:
                    return None
        return list

    New_Resource = {}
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
                            if answer[0] in Variable["BnorthP" + str(i - 1)] and answer[1] in Variable["BsouthP" + str(i - 1)] and answer[2] in Variable["BwestP" + str(i - 1)] and answer[3] in Variable["BeastP" + str(i - 1)]:
                                Constraint[("BnorthP" + str(i - 1), "BsouthP" + str(i - 1), "BwestP" + str(i - 1),
                                        "BeastP" + str(i - 1))].append(tuple(answer))
                                #if "P" + str(i - 1) not in New_Resource:
                                    #New_Resource["P" + str(i - 1)] = []
                                #New_Resource["P" + str(i - 1)].append((answer[0][0],answer[0][1]-1))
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
                            if answer[0] in Variable["SnorthW" + str(i - 1)] and answer[1] in Variable["SsouthW" + str(i - 1)] and answer[2] in Variable["SwestW" + str(i - 1)] and answer[3] in Variable["SeastW" + str(i - 1)]:
                                Constraint[("SnorthW" + str(i - 1), "SsouthW" + str(i - 1), "SwestW" + str(i - 1), "SeastW" + str(i - 1))].append(tuple(answer))
                                #if "W" + str(i - 1) not in New_Resource:
                                    #New_Resource["W" + str(i - 1)] = []
                                #New_Resource["W" + str(i - 1)].append((answer[0][0], answer[0][1] - 1))
            i += 1


    for var in Variable:
        if var not in New_Resource and "north" not in var and "south" not in var and "east" not in var and "west" not in var:
            New_Resource[var]=Variable[var].copy()

    #Update feeling:
    move = ['north', 'south', 'west', 'east']
    for Var in New_Resource:
        for mo in move:
            feel=""
            if "P" in Var:
                feel+="B"
                feel+=mo
                feel+=Var
            else:
                feel += "P"
                feel += mo
                feel += Var
            Variable[feel]=[]
            for positions in New_Resource[Var]:
                if mo=='north':
                    Variable[feel].append((positions[0],positions[1]+1))
                elif mo=='south':
                    Variable[feel].append((positions[0], positions[1] - 1))
                elif mo=='west':
                    Variable[feel].append((positions[0]-1, positions[1]))
                else:
                    Variable[feel].append((positions[0] + 1, positions[1]))

    #
    #for var in New_Resource:
    #    Variable[var] = New_Resource[var].copy()
    #    for Con in Constraint:
    #        if Con[0]==var:
    #            Centers  = Variable[Con[0]]
    #            if "north" in Con[1]:
    #                thisAnswer= findConstraints(Centers, "north")
    #                Constraint[Con] = thisAnswer.copy()
    #                for con in thisAnswer:
    #                    if con[1] not in Variable[Con[1]]:
    #                        Constraint[Con].remove(con)
    #            elif "south" in Con[1]:
    #                thisAnswer = findConstraints(Centers, "south")
    #                Constraint[Con] = thisAnswer.copy()
    #                for con in thisAnswer:
    #                    if con[1] not in Variable[Con[1]]:
    #                        Constraint[Con].remove(con)
    #            elif "west" in Con[1]:
    #                thisAnswer = findConstraints(Centers, "west")
    #                Constraint[Con] = thisAnswer.copy()
    #                for con in thisAnswer:
    #                    if con[1] not in Variable[Con[1]]:
    #                        Constraint[Con].remove(con)
    #            else:
    #                thisAnswer = findConstraints(Centers, "east")
    #                Constraint[Con] = thisAnswer.copy()
    #                for con in thisAnswer:
    #                    if con[1] not in Variable[Con[1]]:
    #                        Constraint[Con].remove(con)



    Diff = []
    for i in range(n_wumpuses):
        Diff.append("W"+str(i))
    for i in range(n_pits):
        Diff.append("P"+str(i))

    def thisites(Dic, CurrentV, n_w, n_p, Storage, Goal, ab):
    #def thisites(DomianW,DomianP,CurrentV,n_w,n_p,Storage,Goal,ab):
        if len(CurrentV)==n_w+n_p:
            if ab=='a' and Goal in CurrentV:
                Storage.append(tuple(CurrentV))
            elif ab=='b' and Goal not in CurrentV:
                Storage.append(tuple(CurrentV))
            return Storage
        if len(CurrentV)<n_w:
            DomianW = Dic["W"+str(len(CurrentV))]
            for i in DomianW:
                thisNode = CurrentV.copy()
                if i not in CurrentV:
                    thisNode.append(i)
                    Storage = thisites(Dic,thisNode,n_w,n_p,Storage,Goal,ab)
        else:
            DomianP = Dic["P"+str(len(CurrentV)-n_w)]
            for i in DomianP:
                thisNode = CurrentV.copy()
                if i not in CurrentV:
                    thisNode.append(i)
                    Storage=thisites(Dic,thisNode,n_w,n_p,Storage,Goal,ab)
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
            if a=="b":
                Constraint[tuple(Diff)] = thisites(New_Resource, [], n_wumpuses, n_pits, [],GoalPosition,a)
            else:
                Constraint[tuple(Diff)] = thisites(New_Resource, [], n_wumpuses, n_pits,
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
