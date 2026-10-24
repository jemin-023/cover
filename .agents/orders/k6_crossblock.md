# Work order k6_crossblock
Objective: write and run `code/kill/k6_crossblock.py`, a diagnostic: can a weak client's lower-layer gradient deviation be predicted from its top-layer deviation using the other clients (cross-block borrowing)?
Workspace: /home/Jemin/Projects/iitb. Touch ONLY `code/kill/k6_crossblock.py` and `code/results/k6_crossblock.txt`. Do NOT modify `code/smallnet.py` or any other file. Import from it: run from `code/` with `sys.path` including `code/`.
Read `code/smallnet.py` (functions make_world, core_bases, Core, loss_grads; globals K, L, PI, LOWEST, N_TRAIN).
Procedure, for seeds 0..4:
1. W0, train, test, _ = sm.make_world(seed); rng = np.random.default_rng(seed+11); U, V = sm.core_bases(W0, train, rng); core = sm.Core(W0, U, V). S = list of zero r x r matrices per layer (as in sm.e6b).
2. Checkpoints: S at 0, 50 and 200 steps of full-batch gradient descent (lr 0.1) on the uniform mixture sum_k PI[k] F_k, using ALL layers for every client (call sm.loss_grads(Ws, X, y, lowest=0), then core.grad(dW, l)).
3. At each checkpoint compute each client's full-batch core gradient G[k][l] for all l (lowest=0, i.e. diagnostic full depth for everyone). Deviation d[k][l] = G[k][l] - sum_j PI[j] G[j][l], flattened.
4. For each held-out client h in 0..4 (report h=4 separately and the average over h): predict the lower-layer deviation z_h = concat(d[h][0], d[h][1]) from its top-layer deviation x_h = d[h][2], using the other 4 clients as training pairs (x_j, z_j):
   (a) pool: predict 0; (b) ridge regression z ≈ B x fitted on the 4 pairs, ridge lambda in {1e-3,1e-2,1e-1,1,10} times mean ||x||^2 (report the best lambda per checkpoint, and also the one chosen by inner leave-one-out on the 4 training clients); (c) scaled nearest neighbour: z_j* * (x_h·x_j*)/||x_j*||^2 with j* = argmax cosine(x_h, x_j).
   Error = ||pred - z_h||^2 / ||z_h||^2 (relative; 1.0 = no better than pool).
Output: print and save to code/results/k6_crossblock.txt a table: rows = checkpoint (0/50/200) × method, columns = rel. error for h=4 (mean over seeds) and mean over all h. Runtime target < 3 min.
Verify: `cd /home/Jemin/Projects/iitb/code && OMP_NUM_THREADS=1 python3 kill/k6_crossblock.py` runs without error and prints the table; the pool row must be exactly 1.0.
Do the work yourself; do not call other agent CLIs or subagents.
Report (max 10 lines): files written, verify result, key numbers, anything left undone. No file contents, no narration.
