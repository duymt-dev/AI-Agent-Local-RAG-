Hướng dẫn cài bamboo stack (bao gồm ollama và flask-app)
1. Cài ollama
    - docker run -d -p 11434:11434 --name ollama ollama/ollama:latest
2. Pull Qwen3:1.7b
    - ollama pull qwen3:1.7b
2. Cài bamboo
    -docker run -d -p 5000:5000 --name bamboo duymt3/bamboo-coopbank-v9:latest
    -docker run -d -p 5000:5000 --name bamboo --restart=always --network bamboo-net -v /mnt/d/Volume/database:/app/Volume/database -v /mnt/d/Volume/embeddings:/app/Volume/embeddings -v /mnt/d/Volume/static:/app/Volume/static -v /mnt/d/Volume/config:/app/Volume/config duymt3/bamboo-coopbank-v9:latest

