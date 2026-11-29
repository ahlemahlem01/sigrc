"""Test de la montée en charge horizontale : un utilisateur connecté est-il accepté par TOUTES les copies de l'API des plans d'action ?

    python scripts/test-scale.py --auth https://sigrc.localtest.me --api https://sigrc.localtest.me:8443

Le script demande l'identifiant et le mot de passe (saisie masquée, rien n'est enregistré), récupère un jeton auprès de l'API
d'authentification, puis :
  1. appelle N fois une route protégée par le répartiteur de charge : chaque copie doit répondre 200 (jamais 401) ;
  2. ouvre N connexions temps réel (SignalR) : chaque copie doit accepter la connexion et répondre à la poignée de main.
Le répartiteur (round robin) distribue les appels entre le worker et les copies web : avec N assez grand, toutes les copies sont touchées.
Le certificat local (autosigné) est accepté : à n'utiliser que sur un environnement de test.
"""
import argparse
import collections
import getpass
import json
import sys

import requests
import urllib3
import websocket

urllib3.disable_warnings()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--auth", required=True, help="adresse publique de l'API d'authentification (émetteur des jetons)")
    ap.add_argument("--api", required=True, help="adresse publique de l'API des plans d'action (derrière le répartiteur)")
    ap.add_argument("--client", default="coficab-frontend")
    ap.add_argument("--calls", type=int, default=30)
    ap.add_argument("--sockets", type=int, default=9)
    args = ap.parse_args()

    user = input("Identifiant : ").strip()
    password = getpass.getpass("Mot de passe (masqué) : ")
    r = requests.post(args.auth.rstrip("/") + "/connect/token", verify=False, timeout=20, data={
        "grant_type": "password", "client_id": args.client, "username": user, "password": password,
        "scope": "openid offline_access action-plan-api"})
    password = None
    if r.status_code != 200:
        print("Connexion refusée :", r.status_code, r.text[:200])
        return 1
    token = r.json()["access_token"]
    print("Jeton obtenu.")
    head = {"Authorization": "Bearer " + token}
    api = args.api.rstrip("/")

    codes = collections.Counter()
    for _ in range(args.calls):
        codes[requests.get(api + "/api/notifications/me/unread-count", headers=head, verify=False, timeout=20).status_code] += 1
    print(f"1. {args.calls} appels protégés -> {dict(codes)}")
    ok1 = set(codes) == {200}

    results = collections.Counter()
    for _ in range(args.sockets):
        try:
            n = requests.post(api + "/hubs/notifications/negotiate?negotiateVersion=1", headers=head, verify=False, timeout=20)
            if n.status_code != 200:
                results[f"negotiate {n.status_code}"] += 1
                continue
            tok = n.json().get("connectionToken") or n.json().get("connectionId")
            cookie = "; ".join(f"{c.name}={c.value}" for c in n.cookies)  # cookie de collage posé par le répartiteur sur /hubs
            ws = websocket.create_connection(
                api.replace("https://", "wss://").replace("http://", "ws://") + f"/hubs/notifications?id={tok}&access_token={token}",
                sslopt={"cert_reqs": 0}, timeout=15, cookie=cookie or None)
            ws.send(json.dumps({"protocol": "json", "version": 1}) + "\x1e")
            reply = ws.recv()
            results["connexion acceptée" if reply.startswith("{}") else f"réponse inattendue {reply[:40]!r}"] += 1
            ws.close()
        except Exception as e:  # noqa: BLE001
            results[f"erreur {type(e).__name__}: {str(e)[:60]}"] += 1
    print(f"2. {args.sockets} connexions temps réel -> {dict(results)}")
    ok2 = set(results) == {"connexion acceptée"}

    print("\nRésultat :", "OK, toutes les copies acceptent l'utilisateur." if ok1 and ok2 else "ÉCHEC, voir ci-dessus.")
    return 0 if ok1 and ok2 else 2


if __name__ == "__main__":
    sys.exit(main())
