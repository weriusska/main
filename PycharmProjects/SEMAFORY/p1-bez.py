from threading import Semaphore, Thread
import time

semA = Semaphore(1)
semB = Semaphore(1)
semC = Semaphore(0)


def printA(ntimes):
    for i in range(ntimes):
        semA.acquire()
        print('A ', end="")
        semB.release()
        semC.release()



def printB(ntimes):
    for i in range(ntimes):
        semB.acquire()
        semB.acquire()
        print('B ', end="")
        semA.release()



def printC(ntimes):
    for i in range(ntimes):
        semC.acquire()
        semC.acquire()
        print('C ', end="")
        semA.release()


how_many = 10
threads = []
threads.append(Thread(target=printA, args=(how_many*2,)))
threads.append(Thread(target=printB, args=(how_many,)))
threads.append(Thread(target=printC, args=(how_many,)))

for thread in threads:
    thread.start()
for thread in threads:
    thread.join()
print("\nAll done")