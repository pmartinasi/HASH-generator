import multiprocessing

# Function to generate IPs for a specific first octet
def generate_ips(start_octet):
    # Open a file for this specific first octet
    filename = f"ip_{start_octet}.txt"
    with open(filename, "w") as archivo:
        for x in range(256):  # second octet
            for y in range(256):  # third octet
                for z in range(256):  # fourth octet
                    ip = f"{start_octet}.{x}.{y}.{z}\n"
                    print(ip, end="")  # You can comment this out if you don't need to print
                    archivo.write(ip)

# Main function to spawn the processes
def main():
    # Create a pool of processes, each responsible for one first octet
    with multiprocessing.Pool(processes=256) as pool:
        pool.map(generate_ips, range(256))  # map generate_ips to first octets 0-255

if __name__ == "__main__":
    main()