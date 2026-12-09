# Governança e segurança dos dados

O MIMIC-IV-Note 2.2 é um recurso de **acesso credenciado**, não um dataset
irrestrito. Cada pesquisador precisa de credenciamento, treinamento CITI e
assinatura do acordo específico. Não basta integrar um grupo cujo professor
ou colega tenha acesso.

Fontes oficiais consultadas:

- https://physionet.org/content/mimic-iv-note/2.2/
- https://physionet.org/about/faqs/
- https://physionet.org/news/post/llm-responsible-use/

A política de uso com LLMs exige não compartilhar os dados com terceiros.
Serviços externos precisam de condições verificáveis de retenção zero, sem
treinamento e sem revisão humana. A política não endossa serviços específicos.
Um modelo de pesos abertos em Colab ainda roda em uma plataforma de terceiros;
pesos abertos **não garantem conformidade**.

Por isso, o notebook público aceita apenas os dados sintéticos do pacote.
Use MIMIC em ambiente local controlado, com pesos obtidos antes do processamento
e `--offline`. Se considerar infraestrutura externa, obtenha validação
institucional sobre contrato, armazenamento, logs e acesso; não presuma que
desativar treinamento ou usar Drive privado resolve todas as exigências.

Não acessar o Drive indicado no enunciado sem comprovação de origem e direitos.
Não tentar contornar autenticação, baixar espelhos públicos ou redistribuir
arquivos. O projeto não implementa download automático do MIMIC.

Os seguintes conteúdos devem permanecer privados: notas, IDs de paciente e
nota, recortes de evidência, respostas brutas, logs com texto e anotações
derivadas. Não publicar exemplos individuais do MIMIC no artigo sem a
autorização exigida; usar exemplos sintéticos. Mesmo dados anonimizados
continuam sujeitos ao DUA.

Antes de publicar:

1. Revise todos os arquivos, inclusive células e outputs de notebooks.
2. Remova qualquer conteúdo MIMIC, credencial, token ou caminho sensível.
3. Publique apenas código, dados sintéticos e métricas agregadas aprovadas.
4. Verifique licenças de código, pesos, referências e arquivos do template.
5. Confirme as exigências éticas e institucionais para o estudo proposto.

Não declare aprovação ética inexistente. Este pipeline não certifica
conformidade jurídica, anonimização ou qualidade clínica.
