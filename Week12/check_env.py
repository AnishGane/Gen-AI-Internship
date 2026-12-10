import sys
from pathlib import Path

from Week12.app.core.settings import ENV_FILES, ROOT, get_settings

def mask(v: str) -> str:
    return "(empty)" if not v else f"{v[:6]}... ({len(v)} chars)"

print("project root :", ROOT)
print("launched from:", Path.cwd())
print("\n.env files checked (later wins):")
for f in ENV_FILES:
    if not f.exists():
        print(f"  [missing] {f}")
        continue
    head = f.read_bytes()[:2]
    enc = "UTF-16 (BAD - re-save as UTF-8)" if head in (b"\xff\xfe", b"\xfe\xff") else "ok"
    names = [ln.split("=", 1)[0].strip() for ln in f.read_text(errors="replace").splitlines()
             if "=" in ln and not ln.lstrip().startswith("#")]
    print(f"  [found]   {f}  encoding: {enc}")
    print(f"            variables: {', '.join(names)}")

s = get_settings()
print("\nwhat the app resolved:")
print("  api key  :", mask(s.openrouter_api_key))
print("  model    :", repr(s.openrouter_model))
print("  base url :", s.openrouter_base_url)
print("  qdrant   :", s.qdrant_url or f"local {s.qdrant_path}", "| key:", mask(s.qdrant_api_key))
print("  embed    :", s.embedding_provider, "/", s.embedding_model)
print("  collection:", s.collection_name, "| min_score:", s.min_score)

if s.openrouter_api_key and s.openrouter_model:
    print("\nRESULT: LLM is configured. If the app still says otherwise, an OLD server is running:")
    print("  stop it (Ctrl+C) and check port 8000:  Get-NetTCPConnection -LocalPort 8000")
else:
    print("\nRESULT: NOT configured ->",
          "api key empty" if not s.openrouter_api_key else "model empty")

if "--call" in sys.argv:
    from Week12.app.workflow.llm import LLMClient
    try:
        out = LLMClient(s).complete([{"role": "user", "content": "Reply with the word: pong"}],
                                    max_tokens=s.llm_max_tokens)
        print("\nOpenRouter call OK ->", out.strip()[:80])
    except Exception as exc:
        print("\nOpenRouter call FAILED ->", getattr(exc, "message", exc))