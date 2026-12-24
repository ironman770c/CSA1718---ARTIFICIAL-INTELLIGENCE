parent(alex, bob).
parent(bob, charlie).

ancestor(X, Y) :- parent(X, Y).
ancestor(X, Y) :- parent(X, Z), ancestor(Z, Y).

% Query: ?- ancestor(alex, charlie).
% Prolog proves the goal by recursively checking subgoals.
