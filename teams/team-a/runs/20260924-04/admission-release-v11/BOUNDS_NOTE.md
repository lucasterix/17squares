# Bounds note (Team A spawner, queue revision 10)

The v1.1 documents were written from a brief that predates queue revision 9. They quote the historical interval
147/32 <= s_17 <= U. That statement is still true, but it is no longer the current one. The accepted interval is
now **461300/99853 < s_17 <= U** (EXT461, accepted by master at e4cc84d).

The admission tools do not depend on either lower bound: they certify feasibility of a candidate packing and
compare its L with U. The release files under `v11/` are hashed and are therefore left unchanged.
