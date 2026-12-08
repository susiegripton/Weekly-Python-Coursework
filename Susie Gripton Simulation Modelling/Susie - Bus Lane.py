from random import randint, choice, sample
import matplotlib.pyplot as plt
import numpy as np

vehicles = []
next_car_number = 1
next_bus_number = 1
co2e_emissions = 0
car_passengers_left = 0
bus_passengers_left = 0
car_left = 0
bus_left = 0
safe_distance = 2
show_output = False

road_length = 100

colours = ["blue", "red", "yellow", "green", "silver", "orange", "purple"]
makes = ["Vauxhall", "Citroen", "Audi", "Ford", "Honda", "Toyota", "Peugeot", "Renault", "Volkswagen", "Hyundai", "Jaguar", "Kia", "Lexus", "Mazda", "Mercedez-Benz", "Nissan", "Alfa Romeo", "BMW", "Fiat"]
bus_numbers = ["1", "86", "8a", "51", "252", "20", "26"]

total_vehicle_limit = 100
simulation_step = 0
vehicles_created = 0

# Set up repeated simulations
number_of_runs = 1000
simulation_steps = 60

passenger_results = []
car_results = []
bus_results = []
co2e_results = []
vehicle_results = []


class Vehicle:
    def __init__(self, make, colour, lane):
        self.make = make
        self.colour = colour
        self.location = 0
        self.destination = road_length
        self.lane = lane

        if self.lane == 1:
            self.passengers = randint(5, 30)
        else:
            self.passengers = randint(1, 5)

        self.speed = 0
        self.max_speed = 5
        self.join()

    def join(self):
        vehicles.append(self)

    def move(self):
        if self.speed < self.max_speed:
            if self.lane == 1:
                self.speed += 1
            else:
                if randint(1, 2) == 1:
                    self.speed += 1

        vehicles_ahead = [v for v in vehicles if v != self and v.lane == self.lane and v.location > self.location]

        if vehicles_ahead:
            nearest_vehicle = min(vehicles_ahead, key=lambda v: v.location)
            gap = nearest_vehicle.location - self.location - 1
            allowed_speed = max(0, gap - safe_distance)
            self.speed = min(self.speed, allowed_speed)

        if self.speed > 0:
            if randint(1, 5) == 1:
                self.speed -= 1

        self.location += self.speed

        if self.location >= self.destination:
            self.leave()

    def leave(self):
        global car_passengers_left, bus_passengers_left
        global car_left, bus_left

        if self.lane == 1:
            bus_passengers_left += self.passengers
            bus_left += 1
        else:
            car_passengers_left += self.passengers
            car_left += 1

        vehicles.remove(self)

        if show_output:
            print(f"{self.make} has left the road with {self.passengers} passengers")

    def report(self):
        print(f"{self.make},{self.colour}, at position {self.location}, lane {self.lane}, passengers:{self.passengers}")


def add_car():
    global next_car_number, vehicles_created

    if any(v.location == 0 and v.lane == 2 for v in vehicles):
        return False

    make = choice(makes)
    colour = choice(colours)
    Vehicle(make, colour, 2)

    next_car_number += 1
    vehicles_created += 1

    if show_output:
        print(f"A {make}({colour}) joined the Main Lane")

    return True


def add_bus():
    global next_bus_number, vehicles_created

    if any(v.location == 0 and v.lane == 1 for v in vehicles):
        return False

    make = choice(bus_numbers)
    Vehicle(make, "yellow", 1)

    next_bus_number += 1
    vehicles_created += 1

    if show_output:
        print(f"{make} joined the Bus Lane")

    return True


def initial_traffic():
    global vehicles_created

    car_positions = list(range(2, 77, 3))

    for position in car_positions:
        make = choice(makes)
        colour = choice(colours)
        car = Vehicle(make, colour, 2)
        car.location = position
        car.speed = randint(0, 1)
        vehicles_created += 1

    bus_positions = [10, 30, 50]

    for position in bus_positions:
        make = choice(bus_numbers)
        bus = Vehicle(make, "yellow", 1)
        bus.location = position
        bus.speed = randint(2, 4)
        vehicles_created += 1


def plot_simulation():
    ax.clear()

    for vehicle in vehicles:
        if vehicle.lane == 1:
            size = 250
        else:
            size = 100

        ax.scatter(vehicle.location, vehicle.lane, color=vehicle.colour, s=size, marker="s", edgecolors="black", zorder=3)
        ax.text(vehicle.location, vehicle.lane + 0.12, vehicle.make, fontsize=8, ha="center", rotation=90)

    ax.axhline(y=1.5, color="black", linestyle="-", linewidth=2)
    ax.set_xlim(-5, 105)
    ax.set_ylim(0.5, 2.8)
    ax.set_yticks([1, 2])
    ax.set_yticklabels(["Bus Lane", "Main Lane"])
    ax.set_xlabel("Position along the road")

    bus_count = sum(1 for v in vehicles if v.lane == 1)
    car_count = sum(1 for v in vehicles if v.lane == 2)

    ax.set_title("Traffic Bus Lane Simulation - \n"
                 f"Cars currently on the road:{car_count} | Buses on the road:{bus_count}\n"
                 f"Passengers left road via car:{car_passengers_left} | "
                 f"Passengers left road via bus:{bus_passengers_left}\n"
                 f"Total number of passengers left the road:"
                 f"{bus_passengers_left + car_passengers_left}")

    ax.grid(axis="x", alpha=0.3)
    fig.canvas.draw_idle()
    plt.pause(0.2)


# Enable interactive plotting
plt.ion()
fig, ax = plt.subplots(figsize=(12, 5))
plt.show(block=False)


# Repeat the simulation
for run in range(number_of_runs):

    show_output = (run == 0)

    if show_output:
        print(f"\nStarting simulation {run + 1} of {number_of_runs}")

    # Reset variables for a new simulation
    vehicles = []

    next_car_number = 1
    next_bus_number = 1

    co2e_emissions = 0

    car_passengers_left = 0
    bus_passengers_left = 0

    car_left = 0
    bus_left = 0

    simulation_step = 0
    vehicles_created = 0

    # Initialise new traffic
    initial_traffic()

    # Complete exactly 60 simulation steps
    for step in range(simulation_steps):

        simulation_step += 1

        # Calculate car emissions
        # Buses are assumed to be electric
        car_count = sum(1 for v in vehicles if v.lane == 2)
        co2e_emissions += car_count * 0.162

        for vehicle in sorted(vehicles[:], key=lambda v: v.location, reverse=True):
            vehicle.move()

        if vehicles_created < total_vehicle_limit:
            if randint(1, 4) == 1:
                add_car()

        if vehicles_created < total_vehicle_limit:
            if randint(1, 8) == 1:
                add_bus()

        bus_count = sum(1 for v in vehicles if v.lane == 1)
        car_count = sum(1 for v in vehicles if v.lane == 2)

        bus_passengers = sum(v.passengers for v in vehicles if v.lane == 1)
        car_passengers = sum(v.passengers for v in vehicles if v.lane == 2)

        # Display information only for the first simulation
        if show_output:
            for vehicle in vehicles:
                vehicle.report()

            print(f"\nCars in Main Lane:{car_count}")
            print(f"\nBus in Bus Lane:{bus_count}")
            print(f"\nVehicles currently on the road:{len(vehicles)}")
            print(f"\nPassengers by bus:{bus_passengers}")
            print(f"\nPassengers by car:{car_passengers}")
            print(f"\nTotal number of passengers:{bus_passengers + car_passengers}")

            plot_simulation()

    # Save results at the end of each simulation
    total = car_passengers_left + bus_passengers_left

    passenger_results.append(total)
    car_results.append(car_left)
    bus_results.append(bus_left)
    co2e_results.append(co2e_emissions)
    vehicle_results.append(vehicles_created)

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
analyse_results(car_results, "Cars that left the road")
analyse_results(bus_results, "Buses that left the road")
analyse_results(vehicle_results, "Vehicles created")

# Display all statistical graphs
plt.show()
