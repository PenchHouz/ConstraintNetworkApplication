"""Inference functions used with backtracking search.

COMP3620/6320 Artificial Intelligence
The Australian National University
Authors: COMP-3620 team
Date:    2022

Student Details
---------------
Student Name: Zhiyuan Hou
Student Number: U7709316
Date: 23/4/2024
"""

import collections
from typing import Callable, Dict, List, Optional, Tuple

from csp import CSP
from collections import deque

Assignment = Dict[str, str]
Pruned = List[Tuple[str, str]]


def forward_checking(var: str, assignment: Assignment, gamma: CSP) -> Optional[Pruned]:
    """Implement the forward checking inference procedure.

    Parameters
    ----------
    var : str
        The name of the variable which has just been assigned.
    assignment : Dict[str, str]
        A Python dictionary of the current assignment. The dictionary maps
        variable names to values. The function cannot change anything in
        `assignment`.
    gamma : CSP
        An instance of the class CSP, representing the constraint network
        to which we are looking for a solution. The function cannot change
        anything in `gamma`.

    Returns
    -------
    pruned_list : Optional[Pruned]
        In the case that the algorithm detects a conflict, the assignment and
        CSP should remain unchanged and the function should return None.

        Otherwise, the algorithm should return a pruned_list, which is a list
        of (variable, value) pairs that will be pruned out of the domains of
        the variables in the problem. Think of this as the "edits" that are
        required to be done on the variable domains.

    """
    # *** YOUR CODE HERE ***
    List = []
    for variable in gamma.variables:
        if variable not in assignment:
            if variable in gamma.conflicts[(var,assignment[var])]:
                Thisdomain = gamma.current_domains[variable].copy()
                if len(Thisdomain) == 0:
                    return None
                for confv in gamma.conflicts[(var,assignment[var])][variable]:
                    if confv in Thisdomain:
                        Thisdomain.remove(confv)
                        if len(Thisdomain)<=0:
                            return None
                        thisNode = (variable,confv)
                        if thisNode not in List:
                            List.append(thisNode)
    return List


def arc_consistency(var: Optional[str], assignment: Assignment, gamma: CSP) -> Optional[Pruned]:
    """Implement the AC-3 inference procedure.

    Parameters
    ----------
    var : Optional[str]
        The name of the variable which has just been assigned. In the case that
        AC-3 is used for preprocessing, `var` will be `None`.
    assignment : Dict[str, str]
        A Python dictionary of the current assignment. The dictionary maps
        variable names to values. The function cannot change anything in
        `assignment`.
    gamma : CSP
        An instance of the class CSP, representing the constraint network
        to which we are looking for a solution. The function cannot change
        anything in `gamma`.

    Returns
    -------
    pruned_list : Optional[Pruned]
        In the case that the algorithm detects a conflict, the assignment and
        CSP should remain unchanged and the function should return None.

        Otherwise, the algorithm should return a pruned_list, which is a list
        of (variable, value) pairs that will be pruned out of the domains of
        the variables in the problem. Think of this as the "edits" that are
        required to be done on the variable domains.

    """
    # *** YOUR CODE HERE ***
    M = deque()
    pruned_list = []
    Domains = {}
    def Revise(v:str, u:str ,gamma:CSP,Assignment:assignment,vdomain,udomian=None) -> Optional[Pruned]:
        pruned_list = []
        Iter = vdomain.copy()
        for vValue in vdomain:
            if u in Assignment:
                if vValue in gamma.conflicts[(u,Assignment[u])][v]:
                    pruned_list.append((v,vValue))
                    Iter.remove(vValue)
                    if len(Iter) == 0:
                        return None
            else:
                Conflict = True
                for uValue in udomian:
                    if uValue not in gamma.conflicts[(v,vValue)][u]:
                        Conflict = False
                        break
                if Conflict:
                    pruned_list.append((v,vValue))
                    Iter.remove(vValue)
                    if len(Iter) == 0:
                        return None
        return pruned_list
    if not assignment:
        for variable in sorted(gamma.variables, key = lambda var: len(gamma.current_domains[var])):
            if len(gamma.current_domains[variable])>1:
                break
            #Domains[variable] = gamma.current_domains[variable].copy()
            for neibor in gamma.neighbours[variable]:
                if (neibor,variable) not in M:
                    M.append((neibor,variable))

        while M:
            currentNode = M.pop()
            if currentNode[0] in Domains or currentNode[1] in Domains:
                if currentNode[1] in Domains and currentNode[0] in Domains:
                    currentPruned = Revise(currentNode[0], currentNode[1], gamma, assignment, Domains[currentNode[0]],
                                           Domains[currentNode[1]])
                else:
                    if currentNode[0] in Domains:
                        currentPruned = Revise(currentNode[0], currentNode[1], gamma, assignment, Domains[currentNode[0]],
                                           gamma.current_domains[currentNode[1]])
                    else:
                        currentPruned = Revise(currentNode[0], currentNode[1], gamma, assignment,gamma.current_domains[currentNode[0]],
                                               Domains[currentNode[1]])
            else:
                currentPruned = Revise(currentNode[0],currentNode[1],gamma,assignment,gamma.current_domains[currentNode[0]],gamma.current_domains[currentNode[1]])
            if currentPruned is not None:
                if len(currentPruned) !=0:
                    for v in currentPruned:
                        if v[0] not in Domains:
                            Domains[v[0]] = gamma.current_domains[v[0]].copy()
                        pruned_list.append(v)
                        Domains[v[0]].remove(v[1])
                    for neibors in gamma.neighbours[currentNode[0]]:
                        if (neibors,currentNode[0]) not in M:
                            #if neibors not in Domains:
                                #Domains[neibors] = gamma.current_domains[neibors].copy()
                            M.append((neibors,currentNode[0]))
                else:
                    continue
            else:
                return None
    else:
        for vars in assignment:
            for neibor in gamma.neighbours[vars]:
                if neibor not in assignment:
                    #Domains[neibor] = gamma.current_domains[neibor].copy()
                    if (neibor,vars) not in M:
                        M.append((neibor,vars))
            while M:
                currentNode = M.pop()
                if currentNode[1] not in assignment:
                    if currentNode[0] in Domains or currentNode[1] in Domains:
                        if currentNode[1] in Domains and currentNode[0] in Domains:
                            currentPruned = Revise(currentNode[0], currentNode[1], gamma, assignment,
                                                   Domains[currentNode[0]],
                                                   Domains[currentNode[1]])
                        else:
                            if currentNode[0] in Domains:
                                currentPruned = Revise(currentNode[0], currentNode[1], gamma, assignment,
                                                       Domains[currentNode[0]],
                                                       gamma.current_domains[currentNode[1]])
                            else:
                                currentPruned = Revise(currentNode[0], currentNode[1], gamma, assignment,
                                                       gamma.current_domains[currentNode[0]],
                                                       Domains[currentNode[1]])
                    else:
                        currentPruned = Revise(currentNode[0], currentNode[1], gamma, assignment,
                                               gamma.current_domains[currentNode[0]],
                                               gamma.current_domains[currentNode[1]])
                    #currentPruned = Revise(currentNode[0],currentNode[1],gamma,assignment,Domains[currentNode[0]],Domains[currentNode[1]])
                else:
                    if currentNode[0] in Domains:
                        currentPruned = Revise(currentNode[0], currentNode[1], gamma, assignment, Domains[currentNode[0]])
                    else:
                        currentPruned = Revise(currentNode[0], currentNode[1], gamma, assignment,
                                               gamma.current_domains[currentNode[0]])
                if currentPruned is not None:
                    if len(currentPruned) !=0:
                        for v in currentPruned:
                            if v[0] not in Domains:
                                Domains[v[0]] =gamma.current_domains[v[0]].copy()
                            pruned_list.append(v)
                            Domains[v[0]].remove(v[1])
                        for neibors in gamma.neighbours[currentNode[0]]:
                            if neibors not in assignment:
                                if (neibors,currentNode[0]) not in M:
                                    #if neibors not in Domains:
                                        #Domains[neibors] = gamma.current_domains[neibors].copy()
                                    M.append((neibors,currentNode[0]))
                    else:
                        continue
                else:
                    return None
    return pruned_list







# -------------------------------------------------------------------------------
# A function use to get the correct inference method for the search
# You do not need to touch this.
# -------------------------------------------------------------------------------

def get_inference_function(inference_type: str) -> Callable:
    """Return the function that does the specified inference."""
    if inference_type == "forward":
        return forward_checking
    if inference_type == "arc":
        return arc_consistency

    # If no inference is specified, we simply do nothing.
    def no_inference(var, assignment, csp):
        return []

    return no_inference
