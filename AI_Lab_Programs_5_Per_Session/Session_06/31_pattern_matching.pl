likes(alex, pizza).
likes(sara, pasta).
likes(john, pizza).
likes(maya, salad).

match_food(Person, Food) :-
    likes(Person, Food).

% Query: ?- match_food(Person, pizza).
