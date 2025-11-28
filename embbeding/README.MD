### Esquematização geral:

-- Agente Embedding

Fornecer informações relevantes, a aprtir de documentos (*pdf, portifólios, etc). Extrair dados em formatos núméricos ( representação em plots) a partir de chunks (partições) dos documentos fornecidos. A ideia dessa parte é que haja usuário que controle a ingestão de informação e assim o meu agente ingeste será repossável por: 

- Consultar informação alocada pelo usuário admin -> extrair os dados em chunks (partições) com limites de caracteres para conservar informações relevantes e semânticos ( investigar sobre esses limites de caracteres) -> transformar em representações númericas ( utilziar numpy e exxtract embedding**) -> salvar em um tipo de banco vetorial (Validar entre Chroma e PInecone {famosos})