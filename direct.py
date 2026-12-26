"""Send single requests to the cache endpoint and print the status lines."""
import hashlib
import os
import socket


def request(method, bucket, key, body=b""):
    head = f"{method} /{bucket}/{key} HTTP/1.1\r\nhost: 127.0.0.1:3129\r\n"
    if method == "PUT":
        head += f"content-length: {len(body)}\r\n"
    with socket.create_connection(("127.0.0.1", 3129), timeout=20) as sock:
        sock.sendall(head.encode() + b"\r\n" + body)
        answer = b""
        while part := sock.recv(65536):
            answer += part
    status = answer.split(b"\r\n", 1)[0].decode()
    return status, answer.split(b"\r\n\r\n", 1)[-1] == body and bool(body)


own = os.environ["SCCACHE_BUCKET"]
name = hashlib.sha256(("direct-" + os.environ["SALT"]).encode()).hexdigest()
key = f"shared/{name[0]}/{name[1]}/{name[2]}/{name}"
for label, bucket in (("own", own), ("other", "another-cache")):
    print("DIRECT PUT", label, request("PUT", bucket, key, b"probe")[0])
    print("DIRECT GET", label, request("GET", bucket, key)[0])
