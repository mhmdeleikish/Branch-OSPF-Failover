# Branch failover | OSPF area 0

**Support ticket** · A direct link between Amman and Irbid is down. Can traffic still reach Irbid via Zarqa? Predict the path and verify it in an isolated Cisco lab.

![Three-site lab](topology.png)

The city names are illustrative. All three routers are Cisco 2911s with one PC per LAN. Use automatic cabling and the following port map. The dashed links are active OSPF links, drawn as alternatives for this particular route.

| Link | Endpoint A | Endpoint B | Cost per direction |
|---|---|---|---:|
| Amman – Irbid | R1 G0/1 10.0.12.1 | R2 G0/1 10.0.12.2 | 10 |
| Amman – Zarqa | R1 G0/2 10.0.13.1 | R3 G0/1 10.0.13.2 | 20 |
| Irbid – Zarqa | R2 G0/2 10.0.23.1 | R3 G0/2 10.0.23.2 | 20 |

Each transit mask is 255.255.255.252. For router number N, connect a PC to G0/0. Give it 10.N.0.10/24 with gateway 10.N.0.1. The LAN interfaces advertise cost 1 and are passive.

## Run the exercise

1. Start with blank routers in Packet Tracer. Decline the initial configuration dialog. Paste [R1.txt](R1.txt), [R2.txt](R2.txt) and [R3.txt](R3.txt) on their corresponding devices from the user EXEC prompt.
2. Wait for two FULL neighbors per router. Check `show ip ospf neighbor`, `show ip ospf interface brief` if available and `show ip route ospf`.
3. From the Amman PC, run `ping 10.2.0.10` and `tracert 10.2.0.10`. Record the hops. On R1 record the route to 10.2.0.0/24.
4. On **lab R1 only**, simulate a direct-link failure from privileged EXEC.

```text
configure terminal
interface GigabitEthernet0/1
 shutdown
end
show ip ospf neighbor
show ip route ospf
```

5. After convergence, rerun the PC checks. Restore the interface with the same commands replacing `shutdown` with `no shutdown`. Confirm both adjacencies return.

| State | Expected route from R1 | Next hop | OSPF metric |
|---|---|---|---:|
| Normal | R1 → R2 | 10.0.12.2 | 10 + 1 = 11 |
| Direct link down | R1 → R3 → R2 | 10.0.13.2 | 20 + 20 + 1 = 41 |
| Restored | R1 → R2 | 10.0.12.2 | 11 |

## Reproduce the calculations

Run `python simulate.py` and `python -m unittest -v` with Python 3.10+ in this directory. The script parses the supplied configuration format, validates the transit address pairs and area statements, then applies Dijkstra's algorithm to the link costs. It also models an isolated R1.

These are calculated predictions. The model does not run OSPF packets, simulate convergence time or measure loss. The files are a build guide and CLI templates, without a saved .pkt file.

**Example customer update** · The alternate path through Zarqa should keep Irbid reachable once routing converges. We will confirm the actual path and return to the shorter link when it recovers.
