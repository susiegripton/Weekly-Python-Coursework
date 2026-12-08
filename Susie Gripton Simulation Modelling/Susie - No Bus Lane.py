from random import randint, choice, sample
import matplotlib.pyplot as plt
import numpy as np

cars = []
next_car_number = 1
car1_passengers_left = 0
car2_passengers_left = 0
car1_left = 0
car2_left = 0
co2e_emissions = 0
safe_distance = 2
show_output = False

road_length = 100

colours = ["blue", "red", "yellow", "green", "silver", "orange", "purple"]
makes = ["Vauxhall", "Citroen", "Audi", "Ford", "Honda", "Toyota", "Peugeot", "Renault", "Volkswagen", "Hyundai", "Jaguar", "Kia", "Lexus", "Mazda", "Mercedez-Benz", "Nissan", "Alfa Romeo", "BMW", "Fiat"]

total_car_limit = 100
simulation_step = 0
cars_created = 0

# Set up repeated simulations
number_of_runs = 1000
simulation_steps = 60

passenger_results = []
car1_results = []
car2_results = []
total_car_results = []
co2e_results = []
vehicle_results = []


class Car:
    def __init__(self, make, colour, lane):
        self.make = make
        self.colour = colour
        self.location = 0
        self.destination = road_length
        self.lane = lane
        self.passengers = randint(1, 5)
        self.speed = 0
        self.max_speed = 5
        self.join()

    def join(self):
        cars.append(self)

    def move(self):
        if self.speed < self.max_speed:
            if randint(1, 2)==1:
                    self.speed+=1

        cars_ahead = [car for car in cars if car != self and car.lane == self.lane and car.location > self.location]

        if cars_ahead:
            nearest_car = min(cars_ahead, key=lambda car: car.location)
            gap = nearest_car.location - self.location - 1
            allowed_speed = max(0, gap - safe_distance)
            self.speed = min(self.speed, allowed_speed)

        if self.speed > 0:
            if randint(1, 5) == 1:
                self.speed -= 1

        self.location += self.speed

        if self.location >= self.destination:
            self.leave()

    def leave(self):
        global car1_passengers_left, car2_passengers_left
        global car1_left, car2_left

        if self.lane == 1:
            car1_passengers_left += self.passengers
            car1_left += 1
        elif self.lane == 2:
            car2_passengers_left += self.passengers
            car2_left += 1

        cars.remove(self)

        if show_output:
            print(f"{self.make} has left the road with {self.passengers} passengers")

    def report(self):
        print(f"{self.make},{self.colour}, lane {self.lane}, passengers:{self.passengers}")


def add_car():
    global next_car_number, cars_created

    lane = choice([1, 2])

    if any(car.location == 0 and car.lane == lane for car in cars):
        return False

    make = choice(makes)
    colour = choice(colours)
    Car(make, colour, lane)

    next_car_number += 1
    cars_created += 1

    if show_output:
        print(f"A {make}({colour}) joined Lane {lane}")

    return True


def initial_traffic():
    global cars_created

    car1_positions = list(range(2, 77, 3))
    car2_positions = list(range(2, 77, 3))

    for position in car1_positions:
        make = choice(makes)
        colour = choice(colours)
        car = Car(make, colour, 1)
        car.location = position
        car.speed = randint(0, 1)
        cars_created += 1

    for position in car2_positions:
        make = choice(makes)
        colour = choice(colours)
        car = Car(make, colour, 2)
        car.location = position
        car.speed = randint(0, 1)
        cars_created += 1


def plot_simulation():
    ax.clear()

    for car in cars:
        ax.scatter(car.location, car.lane, color=car.colour, s=100, marker="s", edgecolors="black", zorder=3)
        ax.text(car.location, car.lane + 0.12, car.make, fontsize=8, ha="center", rotation=90)

    ax.axhline(y=1.5, color="black", linestyle="-", linewidth=2)
    ax.set_xlim(-5, 105)
    ax.set_ylim(0.5, 2.8)
    ax.set_yticks([1, 2])
    ax.set_yticklabels(["Lane 1", "Lane 2"])
    ax.set_xlabel("Position along the road")

    car1_count = sum(1 for car in cars if car.lane == 1)
    car2_count = sum(1 for car in cars if car.lane == 2)

    ax.set_title("Traffic Without Bus Lane Simulation - \n"
                 f"Cars currently in Lane 1: {car1_count}\n"
                 f"Cars currently in Lane 2: {car2_count}\n"
                 f"Total passengers who have left the road: "
                 f"{car1_passengers_left + car2_passengers_left}")

    ax.grid(axis="x", alpha=0.3)
    fig.canvas.draw_idle()
    plt.pause(0.2)


# Enable interactive plotting
plt.ion()
fig, ax = plt.subplots(figsize=(12, 5))
plt.show(block=False)


# Repeat the simulation
for run in range(number_of_runs):

    # Display output only for the first simulation
    show_output = (run == 0)

    if show_output:
        print(f"\nStarting simulation {run + 1} of {number_of_runs}")

    # Reset variables for a new simulation
    cars = []

    next_car_number = 1

    car1_passengers_left = 0
    car2_passengers_left = 0

    car1_left = 0
    car2_left = 0

    co2e_emissions = 0

    simulation_step = 0
    cars_created = 0

    # Initialise new traffic
    initial_traffic()

    # Complete exactly 60 simulation steps
    for step in range(simulation_steps):

        simulation_step += 1

        # Calculate car emissions
        car_count = len(cars)
        co2e_emissions += car_count * 0.162

        for car in sorted(cars[:], key=lambda car: car.location, reverse=True):
            car.move()

        if cars_created < total_car_limit:
            if randint(1, 2) == 1:
                add_car()

        car1_count = sum(1 for car in cars if car.lane == 1)
        car2_count = sum(1 for car in cars if car.lane == 2)

        car1_passengers = sum(car.passengers for car in cars if car.lane == 1)
        car2_passengers = sum(car.passengers for car in cars if car.lane == 2)

        # Display information only for the first simulation
        if show_output:
            for car in cars:
                car.report()

            print(f"\nCars in Lane 1: {car1_count}")
            print(f"\nCars in Lane 2: {car2_count}")
            print(f"\nCars currently on the road: {len(cars)}")
            print(f"\nPassengers in Lane 1: {car1_passengers}")
            print(f"\nPassengers in Lane 2: {car2_passengers}")
            print(f"\nTotal number of passengers: {car1_passengers + car2_passengers}")
            print(f"\nTotal passengers who have left the road: {car1_passengers_left + car2_passengers_left}")

            plot_simulation()

    # Save results at the end of each simulation
    total_passengers = car1_passengers_left + car2_passengers_left
    total_cars_left = car1_left + car2_left

    passenger_results.append(total_passengers)
    car1_results.append(car1_left)
    car2_results.append(car2_left)
    total_car_results.append(total_cars_left)
    co2e_results.append(co2e_emissions)
    vehicle_results.append(cars_created)

    if show_output:
        print("\nSimulation 1 complete!")

        plt.ioff()
        plt.show()


# Statistical analysis
def analyse_results(data, name):

    data = np.array(data)

    print("\n" + "=" * 50)
    print(name)
    print("=" * 50)

    print("Number of simulations:", len(data))
    print(f"Mean: {np.mean(data):.2f}")
    print(f"Variance: {np.var(data):.2f}")
    print(f"Standard deviation: {np.std(data):.2f}")
    print(f"Minimum: {np.min(data):.2f}")
    print(f"Maximum: {np.max(data):.2f}")

    # Histogram
    plt.figure()
    plt.hist(data, bins=10, edgecolor="black")
    plt.xlabel(name)
    plt.ylabel("Frequency")
    plt.title(name + " distribution")

    # Cumulative mean
    cumulative_mean = np.cumsum(data) / np.arange(1, len(data) + 1)

    plt.figure()
    plt.plot(cumulative_mean)
    plt.xlabel("Simulation")
    plt.ylabel("Cumulative mean")
    plt.title(name + " cumulative mean")


print("\nALL SIMULATIONS COMPLETE!")
print("Completed simulations:", len(passenger_results))

analyse_results(passenger_results, "Total passengers transported")
analyse_results(co2e_results, "Modelled car CO2e emissions")
analyse_results(car1_results, "Cars that left Lane 1")
analyse_results(car2_results, "Cars that left Lane 2")
analyse_results(total_car_results, "Total cars that left the road")
analyse_results(vehicle_results, "Vehicles created")

# Display all statistical graphs
plt.show()

