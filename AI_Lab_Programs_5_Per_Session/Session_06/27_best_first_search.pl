edge(a, b).
edge(a, c).
edge(b, d).
edge(c, d).

heuristic(a, 4).
heuristic(b, 2).
heuristic(c, 1).
heuristic(d, 0).

best_first(Start, Goal, Path) :-
    search([[Start]], Goal, ReversePath),
    reverse(ReversePath, Path).

search([[Goal|Rest]|_], Goal, [Goal|Rest]).
search([ [Node|Path] | Others], Goal, Result) :-
    findall([Next,Node|Path],
            (edge(Node, Next), \+ member(Next, [Node|Path])),
            Children),
    append(Others, Children, NewOpen),
    sort_open(NewOpen, Sorted),
    search(Sorted, Goal, Result).

sort_open(Open, Sorted) :-
    map_list_to_pairs(path_score, Open, Pairs),
    keysort(Pairs, SortedPairs),
    pairs_values(SortedPairs, Sorted).

path_score([Node|_], H) :- heuristic(Node, H).

% Query: ?- best_first(a, d, Path).
