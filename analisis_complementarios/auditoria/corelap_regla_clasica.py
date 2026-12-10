# Reejecuta las variantes base con la regla de seleccion clasica (relacion mas fuerte con CUALQUIER area colocada,
# desempate por TCR) sustituyendo solo esa parte; el resto del modelo queda igual. Ejecutar desde una COPIA de salida_BIOCRETO.
import sys, os, numpy as np
sys.path.insert(0, os.getcwd())
import modelo_corelap_BIOCRETO as m
src = open(m.__file__, encoding="utf-8").read()
viejo = """            for nivel in NIVELES:
                for p in colocadas:
                    cand = [a for a in pendientes if M[(p, a)] == nivel]
                    if cand:
                        sig = max(cand, key=clave_desempate)
                        motivo = f"relacion {nivel} con {p}"
                        break
                if sig is not None:
                    break"""
nuevo = """            for nivel in NIVELES:
                cand = [a for a in pendientes if any(M[(p, a)] == nivel for p in colocadas)]
                if cand:
                    sig = max(cand, key=clave_desempate)
                    motivo = f"relacion {nivel} (regla clasica)"
                    break"""
assert viejo in src
ns = {"__file__": m.__file__, "__name__": "mod_clasico"}
exec(compile(src.replace(viejo, nuevo).replace('if __name__ == "__main__":', 'if False:'), "mod_clasico", "exec"), ns)
R, obj, res = ns["ejecutar_configuracion"](2.5, "G-base", "exp5", "M0", 1)
P = ns["P"]
for k, v in res.items():
    if v["lab"] is None:
        print(k, "sin colocacion"); continue
    e = ns["evaluar"](v["F"], v["rt"], ns["matriz"]("M0"), P["escalas"]["R_IDL"]["PG10"], P["flujos_por_pedido"]["F-DU"], 0.5, 1)
    print(k, "factible" if v["factible"] else "NO factible", [kk for kk, vv in v["chk"].items() if not vv],
          "orden", [x["area"] for x in v["log"] if x.get("modo") == "CORELAP"],
          "IDL*=%.3f A=%d X=%d LDveh=%.1f" % (e["IDL_norm"], e["A_cumplidas"], e["X_presentes"], v["esp"]["LD_veh_DU"]))
