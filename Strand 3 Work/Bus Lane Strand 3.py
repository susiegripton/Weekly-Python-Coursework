from random import randint, choice, sample
import matplotlib.pyplot as plt
import time

vehicles=[]
next_car_number=1
next_bus_number=1
car_passengers_left=0
bus_passengers_left=0
safe_distance=2

road_length=100

colours=["blue","red","yellow","green","silver","orange","purple"]
makes=["Vauxhall","Citroen","Audi","Ford","Honda","Toyota","Peugeot","Renault","Volkswagen","Hyundai","Jaguar","Kia","Lexus","Mazda","Mercedez-Benz","Nissan","Alfa Romeo","BMW","Fiat"]
bus_numbers=["1","86","8a","51","252","20","26"]

total_vehicle_limit=100
simulation_step=0
vehicles_created=0

class Vehicle:
    def __init__(self,make,colour,lane):
        self.make=make
        self.colour=colour
        self.location=0
        self.destination=road_length
        self.lane=lane
        if self.lane==1:
            self.passengers=randint(5,30)
        else:
            self.passengers=randint(1,5)
        self.speed=0
        self.max_speed=5
        self.join()
    def join(self):
        vehicles.append(self)
    def move(self):
        if self.speed<self.max_speed:
            if self.lane==1:
                self.speed+=1
            else:
                if randint(1,2)==1:
                    self.speed+=1
        vehicles_ahead=[v for v in vehicles if v !=self and v.lane==self.lane and v.location>self.location]
        if vehicles_ahead:
            nearest_vehicle=min(vehicles_ahead,key=lambda v: v.location)
            gap=nearest_vehicle.location-self.location-1
            allowed_speed=max(0,gap-safe_distance)
            self.speed=min(self.speed,allowed_speed)
        if self.speed>0:
            if randint(1,5)==1:
                self.speed-=1
        self.location+=self.speed
        if self.location>=self.destination:
            self.leave()
    def leave(self):
        global car_passengers_left,bus_passengers_left
        if self.lane==1:
            bus_passengers_left+=self.passengers
        else:
            car_passengers_left+=self.passengers
        vehicles.remove(self)
        print(f"{self.make} has left the road "f"with {self.passengers} passengers")
    def report(self):
        print(f"{self.make},{self.colour},"f"at position {self.location},"f"lane {self.lane},"f"passengers:{self.passengers}")
        
def add_car():
    global next_car_number,vehicles_created

    if any(v.location==0 and v.lane==2
           for v in vehicles):
        return False
    make=choice(makes)
    colour=choice(colours)
    Vehicle(make,colour,2)
    next_car_number+=1
    vehicles_created+=1

    print(f"A {make}({colour}) joined the Main Lane")
    return True

def add_bus():
    global next_bus_number,vehicles_created

    if any(v.location==0 and v.lane==1
           for v in vehicles):
        return False
    make=choice(bus_numbers)
    Vehicle(make,"yellow",1)
    next_bus_number+=1
    vehicles_created+=1

    print(f"{make} joined the Bus Lane")
    return True

def initial_traffic():
    global vehicles_created
    car_positions=list(range(2,77,3))
    for position in car_positions:
        make=choice(makes)
        colour=choice(colours)
        car=Vehicle(make,colour,2)
        car.location=position
        car.speed=randint(0,1)
        vehicles_created+=1
    bus_positions=[10,30,50]
    for position in bus_positions:
        make=choice(bus_numbers)
        bus=Vehicle(make,"yellow",1)
        bus.location=position
        bus.speed=randint(2,4)
        vehicles_created+=1
    
def plot_simulation():
    ax.clear()
    for vehicle in vehicles:
        if vehicle.lane==1:
            size=250
        else:
            size=100
        ax.scatter(vehicle.location,vehicle.lane,color=vehicle.colour,s=size,marker="s",edgecolors="black",zorder=3)
        ax.text(vehicle.location,vehicle.lane+0.12,vehicle.make,fontsize=8,ha="center",rotation=90)
    ax.axhline(y=1.5,color="black",linestyle="-",linewidth=2)
    ax.set_xlim(-5,105)
    ax.set_ylim(0.5,2.8)
    ax.set_yticks([1,2])
    ax.set_yticklabels(["Bus Lane","Main Lane"])
    ax.set_xlabel("Position along the road")
    bus_count=sum(1 for v in vehicles if v.lane==1)
    car_count=sum(1 for v in vehicles if v.lane==2)
    ax.set_title("Traffic Bus Lane Simulation - \n" f"Cars currently on the road:{car_count} | Buses on the road:{bus_count}\n"f"Passengers left road via car:{car_passengers_left} | "f"Passengers left road via bus:{bus_passengers_left}\n"f"Total number of passengers left the road:"f"{bus_passengers_left + car_passengers_left}")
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
    for vehicle in sorted(vehicles[:],key=lambda v:v.location,reverse=True):
        vehicle.move()
    if vehicles_created<total_vehicle_limit:
        if randint(1,4)==1:
            add_car()
    if vehicles_created<total_vehicle_limit:
        if randint(1,8)==1:
            add_bus()
    for vehicle in vehicles:
        vehicle.report()
    bus_count=sum(1 for v in vehicles if v.lane==1)
    car_count=sum(1 for v in vehicles if v.lane==2)
    bus_passengers=sum(v.passengers for v in vehicles if v.lane==1)
    car_passengers=sum(v.passengers for v in vehicles if v.lane==2)
    print(f"\nCars in Main Lane:{car_count}")
    print(f"\nBus in Bus Lane:{bus_count}")
    print(f"\nVehicles currently on the road:{len(vehicles)}")
    print(f"\nPassengers by bus:{bus_passengers}")
    print(f"\nPassengers by car:{car_passengers}")
    print(f"\nTotal number of passengers:"f"{bus_passengers + car_passengers}")
    plot_simulation()

print("\nAll vehicles have reached their destinations!")
plt.ioff()
plt.show()
