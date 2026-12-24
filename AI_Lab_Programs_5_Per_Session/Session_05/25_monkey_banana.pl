at(monkey, door).
at(box, window).
at(bananas, middle).

can_get_bananas :-
    at(monkey, door),
    at(box, window),
    write('Monkey walks to the box.'), nl,
    write('Monkey pushes the box to the middle.'), nl,
    write('Monkey climbs onto the box.'), nl,
    write('Monkey got the bananas.').

% Query: ?- can_get_bananas.
