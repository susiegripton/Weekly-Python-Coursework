from random import randint, choice, sample
import matplotlib.pyplot as plt
import time

cars=[]
next_car_number=1
car1_passengers_left=0
car2_passengers_left=0
safe_distance=2

road_length=100

colours=["blue","red","yellow","green","silver","orange","purple"]
makes=["Vauxhall","Citroen","Audi","Ford","Honda","Toyota","Peugeot","Renault","Volkswagen","Hyundai","Jaguar","Kia","Lexus","Mazda","Mercedez-Benz","Nissan","Alfa Romeo","BMW","Fiat"]


total_car_limit=100
simulation_step=0
cars_created=0

class Car:
    def __init__(self,make,colour,lane):
        self.make=make
        self.colour=colour
        self.location=0
        self.destination=road_length
        self.lane=lane
        self.passengers=randint(1,5)
        self.speed=0
        self.max_speed=5
        self.join()
    def join(self):
        global cars
        cars.append(self)
    def move(self):
        if self.speed<self.max_speed:
            self.speed+=1
        cars_ahead=[car for car in cars if car !=self and car.lane==self.lane and car.location>self.location]
        if cars_ahead:
            nearest_car=min(cars_ahead,key=lambda car: car.location)
            gap=nearest_car.location-self.location-1
            allowed_speed=max(0,gap-safe_distance)
            self.speed=min(self.speed,allowed_speed)
        if self.speed>0:
            if randint(1,5)==1:
                self.speed-=1
        self.location+=self.speed
        if self.location>=self.destination:
            self.leave()
    def leave(self):
        global car1_passengers_left,car2_passengers_left
        if self.lane==1:
            car1_passengers_left+=self.passengers
        elif self.lane==2:
            car2_passengers_left+=self.passengers
        cars.remove(self)
        print(f"{self.make} has left the road "f"with {self.passengers} passengers")
    def report(self):
        print(f"{self.make},{self.colour},"f"lane {self.lane},"f"passengers:{self.passengers}")


def add_car():
    global next_car_number,cars_created
    lane=choice([1,2])
    if any(car.location==0 and car.lane==lane
           for car in cars):
        return False
    make=choice(makes)
    colour=choice(colours)
    Car(make,colour,lane)
    next_car_number+=1
    cars_created+=1
    if car.lane==2:
        print(f"A {make}({colour}) joined the Lane 2")
    else:
        print(f"A {make}({colour}) joined the Lane 1")
    return True

def initial_traffic():
    global cars_created
    car1_positions=list(range(2,77,3))
    car2_positions=list(range(2,77,3))
    for position in car1_positions:
        make=choice(makes)
        colour=choice(colours)
        car=Car(make,colour,1)
        car.location=position
        car.speed=randint(0,1)
        cars_created+=1
    for position in car2_positions:
        make=choice(makes)
        colour=choice(colours)
        car=Car(make,colour,2)
        car.location=position
        car.speed=randint(0,1)
        cars_created+=1
    
def plot_simulation():
    ax.clear()
    for car in cars:
        ax.scatter(car.location,car.lane,color=car.colour,s=100,marker="s",edgecolors="black",zorder=3)
        ax.text(car.location,car.lane+0.12,car.make,fontsize=8,ha="center",rotation=90)
    ax.axhline(y=1.5,color="black",linestyle="-",linewidth=2)
    ax.set_xlim(-5,105)
    ax.set_ylim(0.5,2.8)
    ax.set_yticks([1,2])
    ax.set_yticklabels(["Lane 1","Lane 2"])
    ax.set_xlabel("Position along the road")
    car1_count=sum(1 for car in cars if car.lane==1)
    car2_count=sum(1 for car in cars if car.lane==2)
    ax.set_title("Traffic Without Bus Lane Simulation - \n"f"Cars currently in Lane 1: {car1_count}  \n"f"Cars currently in Lane 2: {car2_count} \n"f"Total number of passengers left the road:"f"{car1_passengers_left + car2_passengers_left}")
    ax.grid(axis="x",alpha=0.3)
    fig.canvas.draw_idle()
    plt.pause(0.2)

initial_traffic()

plt.ion()
fig,ax=plt.subplots(figsize=(12,5))
plt.show(block=False)
start_time=time.monotonic()
simulation_duration=60

while time.monotonic()-start_time<simulation_duration:
    if not plt.fignum_exists(fig.number):
        break
    simulation_step+=1
    for car in sorted(cars[:],key=lambda car:car.location,reverse=True):
        car.move()
    if cars_created<total_car_limit:
        if randint(1,2)==1:
            add_car()

    for car in cars:
        car.report()
    car1_count=sum(1 for car in cars if car.lane==1)
    car2_count=sum(1 for car in cars if car.lane==2)
    car1_passengers=sum(car.passengers for car in cars if car.lane==1)
    car2_passengers=sum(car.passengers for car in cars if car.lane==2)
    print(f"\nCars in Lane 2:{car2_count}")
    print(f"\nBus in Lane 1:{car1_count}")
    print(f"\nCars currently on the road:{len(cars)}")
    print(f"\nTotal number of passengers:"f"{car1_passengers + car2_passengers}")
    print(f"\nTotal number of passengers left the road:"f"{car1_passengers_left + car2_passengers_left}")
    plot_simulation()

print("\nAll vehicles have reached their destinations!")
plt.ioff()
plt.show()

