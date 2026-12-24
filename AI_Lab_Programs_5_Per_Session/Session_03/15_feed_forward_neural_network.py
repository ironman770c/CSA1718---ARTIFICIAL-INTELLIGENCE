import math

def sigmoid(x):
    return 1 / (1 + math.exp(-x))

x1 = float(input("Enter first input (0 or 1): "))
x2 = float(input("Enter second input (0 or 1): "))
w1, w2, bias = 1, 1, -1.5
weighted_sum = x1 * w1 + x2 * w2 + bias
output = sigmoid(weighted_sum)
print("Neural Network Output:", round(output, 2))
print("Prediction:", 1 if output >= 0.5 else 0)
