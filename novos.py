# Lê saida.txt do nuvem.py, ignora links já vistos e escreve novos.md + titulo.txt
import os
vis = set(open("vistos.txt").read().split()) if os.path.exists("vistos.txt") else set()
novos = []
for l in open("saida.txt", encoding="utf-8", errors="ignore"):
    if not l.startswith("ACHADO|"):
        continue
    p = [x.strip() for x in l.split("|")]
    if p[-1] in vis:
        continue
    vis.add(p[-1]); novos.append(p)
if novos:
    dono = os.environ.get("GITHUB_REPOSITORY_OWNER", "")
    corpo = "\n".join(f"- **{p[1]}** · {p[2]} · {p[3]} · {p[4]}\n  {p[5]}" for p in novos)
    open("novos.md", "w", encoding="utf-8").write(corpo + (f"\n\n@{dono}" if dono else ""))
    open("titulo.txt", "w", encoding="utf-8").write(f"{novos[0][1]} {novos[0][2]} {novos[0][3]}")
open("vistos.txt", "w").write("\n".join(sorted(vis)[-3000:]) + "\n")
print(len(novos), "novos")
