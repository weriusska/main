from threading import Semaphore, Thread

#global variables
A: int = 0
B: int = 0
C: int = 3

#define semaphores
semP1 = Semaphore(1)
semP2 = Semaphore(0)
semP3 = Semaphore(0)
semP4 = Semaphore(0)
#...

def threadP1():

    global A
    global B
    global C

    semP1.acquire()
    A = 10
    semP2.release()

    semP1.acquire()
    B = B + 5
    C = C + A
    print("Thread P1 is done...")

def threadP2():

    global A
    global B
    global C

    semP2.acquire()
    B = B + C
    semP3.release()

    semP2.acquire()
    A = A + B
    print("Thread P2 is done...")

def threadP3():

    global A
    global B
    global C

    semP3.acquire()
    C = B + 10
    semP4.release()

    semP3.acquire()
    A = 2 * A
    B = B + A
    print("Thread P3 is done...")

def threadP4():

    global A
    global B
    global C
    semP4.acquire()
    print("Sum result: ",A," + ",B," + ",C," = ",(A + B + C))
    print("Thread P4 is done...")
    semP1.release()
    semP2.release()
    semP3.release()

threads = []
threads.append(Thread(target=threadP1))
threads.append(Thread(target=threadP2))
threads.append(Thread(target=threadP3))
threads.append(Thread(target=threadP4))

for thread in threads:
    thread.start()
for thread in threads:
    thread.join()
print("All done")