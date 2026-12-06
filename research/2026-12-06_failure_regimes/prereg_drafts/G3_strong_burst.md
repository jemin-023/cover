# G3 draft: SAFE2 under a strong-client dropout burst

- **Toy result (R3):** SAFE2 is the most stable clipped arm under strong-client bursts. A long weak-only stretch still
  degrades it.
- **World:** X. Clients 0–2 are forced absent in rounds 15–17, applied to the presence mask after the usual draw.
- **Arms:** SAFE2 and FedNova-clip, each with and without the burst (the no-burst baseline is rerun on the same
  device). Dev seeds 170–172. 2 × 2 × 3 = 12 runs = 1.2 T4-h.
- **Reading:** paired change in final F from the burst; D1/D2 flags as in LM9. The toy predicts that FedNova-clip
  suffers more than SAFE2.
- **The cheaper demo-relevant check needs no GPU:** run the Flower tiny profile with COVER-clip vs SAFE2 once M4 lands,
  kill nodes 0–2 for 3 rounds, and record the loss trace.
