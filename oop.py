# Base class
class Animal:
    def __init__(self, name):
        self.name = name

    def speak(self):
        return f"{self.name} makes a sound"

# Derived class
class Dog(Animal):
    def speak(self):
        return f"{self.name} barks"

# Another derived class
class Cat(Animal):
    def speak(self):
        return f"{self.name} meows"

# Testing Inheritance
dog = Dog("Buddy")
cat = Cat("Whiskers")

print(dog.speak())  # Output: Buddy barks
print(cat.speak())  # Output: Whiskers meows



# Base class
class Shape:
    def area(self):
        pass  # abstract method

# Derived class
class Rectangle(Shape):
    def __init__(self, width, height):
        self.width = width
        self.height = height

    def area(self):
        return self.width * self.height

# Another derived class
class Circle(Shape):
    def __init__(self, radius):
        self.radius = radius

    def area(self):
        return 3.14 * self.radius * self.radius

# Function using polymorphism
def print_area(shape):
    print(f"The area is: {shape.area()}")

# Testing Polymorphism
shapes = [Rectangle(4, 5), Circle(3)]

for shape in shapes:
    print_area(shape)
