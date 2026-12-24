from sklearn.tree import DecisionTreeClassifier

X = [[2], [3], [4], [5], [6], [7], [8], [9]]
y = [0, 0, 0, 1, 1, 1, 1, 1]

model = DecisionTreeClassifier(random_state=0)
model.fit(X, y)
hours = int(input("Enter study hours: "))
prediction = model.predict([[hours]])[0]
print("Prediction:", "Pass" if prediction == 1 else "Fail")
