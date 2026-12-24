can_fly(eagle).
can_fly(parrot).
can_fly(pigeon).
cannot_fly(ostrich).
cannot_fly(penguin).

bird_fly(Bird) :- can_fly(Bird), write('Bird can fly.'), !.
bird_fly(Bird) :- cannot_fly(Bird), write('Bird cannot fly.'), !.
bird_fly(_) :- write('Bird information not available.').

% Query: ?- bird_fly(eagle).
