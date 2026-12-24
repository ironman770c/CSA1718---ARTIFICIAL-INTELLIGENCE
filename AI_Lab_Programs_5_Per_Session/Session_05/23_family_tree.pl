male(john).
male(paul).
male(david).
female(mary).
female(lisa).
female(anna).

parent(john, paul).
parent(mary, paul).
parent(paul, david).
parent(lisa, david).
parent(paul, anna).

father(X, Y) :- parent(X, Y), male(X).
mother(X, Y) :- parent(X, Y), female(X).
brother(X, Y) :- parent(P, X), parent(P, Y), male(X), X \= Y.
sister(X, Y) :- parent(P, X), parent(P, Y), female(X), X \= Y.
grandparent(X, Y) :- parent(X, Z), parent(Z, Y).

% Query: ?- grandparent(john, david).
