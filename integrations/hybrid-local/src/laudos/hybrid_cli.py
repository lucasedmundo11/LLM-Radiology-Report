import argparse
from pathlib import Path

from laudos.backends import GGUFBackend
from laudos.hybrid import HybridAgents, PROMPT, RECONSTRUCTION_PROMPT
from laudos.llm_analysis import run


def main(argv=None):
    parser = argparse.ArgumentParser(description="Private, offline hybrid text review with per-note checkpoints.")
    parser.add_argument("--input", required=True)
    parser.add_argument("--weights", required=True, help="First GGUF split or single GGUF file.")
    parser.add_argument("--model-id", choices=("Qwen2.5-7B-Instruct-GGUF", "Qwen2.5-1.5B-Instruct-GGUF"),
                        default="Qwen2.5-7B-Instruct-GGUF")
    parser.add_argument("--output", default="outputs/private/hybrid-qwen7")
    parser.add_argument("--authorized", action="store_true")
    parser.add_argument("--gpu-layers", type=int, default=-1, help="-1: native GPU offload; 0: CPU.")
    parser.add_argument("--stop-after", type=int, default=10)
    parser.add_argument("--max-input-tokens", type=int, default=3072)
    parser.add_argument("--max-new-tokens", type=int, default=512)
    args = parser.parse_args(argv)

    def factory(**kwargs):
        backend = GGUFBackend(args.weights, gpu_layers=args.gpu_layers,
                              max_input_tokens=kwargs["max_input_tokens"],
                              max_new_tokens=kwargs["max_new_tokens"], model_id=args.model_id)
        return HybridAgents(backend)

    folder = Path(__file__).parent
    try:
        run(args.input, args.output, args.authorized,
            device=f"gguf-gpu-layers-{args.gpu_layers}", stop_after=args.stop_after,
            max_input_tokens=args.max_input_tokens, max_new_tokens=args.max_new_tokens,
            agent_factory=factory,
            extra_code_files=(folder / "hybrid.py", folder / "backends.py", Path(__file__)),
            agent_prompt_text=PROMPT + RECONSTRUCTION_PROMPT)
    except KeyboardInterrupt:
        print("Interrupted: every completed note is saved. Use the identical command to resume.")
        raise SystemExit(130)


if __name__ == "__main__":
    main()
