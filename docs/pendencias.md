# Pendências da revisão (PECON-D-26-00178), 11/12/2026

Estado lido hoje nos três Docs (Manuscript, Supplementary, Response Letter), na planilha-índice e nos PRs #7, #9, #10 e #11.
Legenda: **[outra frente]** depende de outra thread; **[você]** decisão ou dado seu; **[sugestão]** vou deixar como sugestão no Doc, com comentário citando o R#-x; **[figura]** entra na revisão das figuras.

## 1. Ainda abertos por comentário da carta

| Comentário | O que falta | Tipo |
|---|---|---|
| R2-9.1 | Resposta vazia na carta. Falta o parágrafo da Discussão comparando com Haddad 2015 (~70% de borda), Brinck 2017, Fischer 2021, Matricardi 2020, Bullock 2020 etc.; essas referências ainda não estão na lista | [outra frente: fragmentos] |
| R1-17, R2-5.4, R2-2.3 (parte fragmentos) | Tabela S13 e Fig. S6 a/b/c ainda são placeholder | [outra frente: fragmentos, aguarda seu CSV] |
| R1-03, R1-16, R1-17, R1-18, R1-21, R2-5.2, R2-5.3 | Tabela S4 (evidências por limiar) é placeholder. A carta cita Nunes 2023, Bourgoin 2024, Harper 2024, Parra-Sanchez & Banks-Leite 2020, Oliveira Júnior 2026, Boscolo 2008 e Cochrane & Laurance 2002, que **não estão** na lista de referências do manuscrito | [você] |
| R1-05, R1-06, R2-10.1, R2-10.1b | Graphical abstract v3 aguarda sua aprovação; carta ainda com "[PENDING — design]". Conferir se o GA tem o mapa de exposição combinada (nº de vetores por pixel) que a carta promete | [você] + [figura] |
| R1-26 | Mapas da Fig. 2 em escala sequencial: FEITO (fig2_maps_v2, no Doc como sugestão); carta: thread de texto atualiza | [texto] |
| R2-4.1 | Fig. S1 (fluxograma) ainda é rascunho "to be redrawn" | [figura] |
| R2-8.9, R2-6.1 | A carta diz que a Fig. 3 tem gradiente de anos e trajetórias; a legenda da Fig. 3 ainda diz "Each point represents a year. Points are colored by biome" | [figura] + [sugestão] |
| R2-2.1 | URL do repositório e DOI do Zenodo (placeholders ficam até o fim) | [você, no fim] |
| R2-11.1b | Autores de Manes et al. 2025; data de acesso de MapBiomas 2026a | [você] |
| R2-11.1 | A carta diz "All Google Docs comments were removed": remover todos os comentários de trabalho antes de submeter | [você, no fim] |
| Carta (abertura e fecho) | Tirar "Responses requiring technical validation and new analyses remain to be completed…" e "…will ensure that all responses are reconciled…" antes de submeter | [sugestão] |

## 2. Inconsistências encontradas na revisão geral

| # | Onde | Problema | Origem |
|---|---|---|---|
| C1 | Manuscrito (Métodos fogo, Resultados, Discussão) | O código conta o fogo desde **1985** (Box 1, Tab. S12, carta R2-3.4 também dizem 1985), mas os Métodos dizem "between 1986 and 2024" e "up to 39 classes"; Resultados "between 1986 and 2024"; Discussão "since 1986" | R2-3.4, R2-1.7 |
| C2 | Manuscrito + Texto S1 × carta | LSMetrics citado como Niebuhr et al. 2018 no texto e como Vancine et al. 2025 na carta | R2-3.0, R2-3.2 |
| C3 | Carta R2-6.3 | "21 of 30" testes de isolamento; são 29 testáveis (Pantanal ≥10 km não testado; Tab. S6 soma 21+6+2=29) | R2-6.3 |
| C4 | Carta R1-19 e R2-5.7 | Citam a Tab. S6 para valores por limiar; os valores por limiar estão na Tab. S5 (a S6 são os testes de tendência) | R1-19, R2-5.7 |
| C5 | Carta R1-21 | Kendall's W atribuído à Fig. S4; o W está na Tab. S7 | R1-21, R2-9.4 |
| C6 | Carta R1-15 | Diz que a Tabela 1 explica o cerradão; a Tabela 1 não menciona (está nos Métodos e na Tab. S2) | R1-15 |
| C7 | Carta R2-8.6 | "A table … was added" sem número (são as Tabs. S5 e S10) | R2-8.6 |
| C8 | Carta R2-5.4 × Limitações | A carta diz que manchas < 1 ha são discutidas nas Limitações; o parágrafo de Limitações não fala disso | R2-5.4 |
| C9 | Limitações + carta R2-9.3 | Revisor pediu também denominador variável, efeitos de projeção e incerteza na escolha de limiares; faltam no parágrafo e na resposta | R2-9.3 |
| C10 | Métodos (acurácia) | "93.4% … (84.1–97.8% across biomes)" não bate com a Tab. S17 (85.9–95.9% por bioma) | R2-2.3 |
| C11 | Suplementar Fig. S4 | Legenda lista só borda, manchas e fogo; a Tab. S7 inclui isolamento | R2-9.4 |
| C12 | Suplementar Fig. S5 | Legenda ainda diz "Isolation will be added…"; a Tab. S9 já tem isolamento | R2-6.2 |
| C13 | Texto S1 | Diz "exclusive classes" para as distâncias; no texto os limiares são cumulativos (≥ d) | R1-19, R2-3.5 |
| C14 | Manuscrito (Intro, Discussão, Conclusões) | "past four decades", "four decades of … data", "last four decades" ainda presentes | R2-1.7 |
| C15 | Manuscrito (Intro, Métodos) | "relative contribution of each factor" (pergunta 2 e Métodos) contradiz a resposta de que variância = covariação | R2-6.1, R2-1.2 |
| C16 | Discussão | "Amazon and Cerrado exhibited the largest increases in both absolute and proportional edge areas" (Amazônia = absoluto; Cerrado = relativo) | R2-8.2, R2-6.4 |
| C17 | Discussão + Conclusões | "frontier", "historically modified", "pristine" sem definição; "ecological thresholds where recovery becomes uncertain"; "Recurrent fires … are affecting forest structure"; "increased consistently" | R2-1.7, R2-9.5, R1-09, R2-6.3 |
| C18 | Abstract, Data Availability | "at multiple scales", "multiscale maps" | R2-1.4 |
| C19 | Discussão | "Despite the extent of forest degradation" | R2-1.1 |
| C20 | Métodos | Não diz que borda, manchas e fogo vêm das estatísticas do Módulo de Degradação Col. 11 (a carta AE-1 e R2-3.1 dizem) | AE-1, R2-3.1 |
| C21 | Métodos e Discussão | "Table S18" sem "Supplementary" | R2-11.1 |
| C22 | Carta R1-31 | Diz que Barlow 2003 e Brando 2014 foram citados nesse parágrafo da Discussão; não estão lá | R1-31 |
| C23 | Planilha-índice e comentários do Doc | Desatualizados: [#005] "136 of 138", [#080/#090/#091] "[ISOL]", [#096] "loadings 0.68", [#097] "30.3%"; tags [#117]–[#120] repetidas para duas mudanças diferentes | — |
| C24 | Repositório × Suplementar | Arquivos com numeração antiga (tableS3_trends = Tab. S6; tableS4_rates = S10; tableS5 = S8/S9; tableS6 = S7/S16; tableS7 = S11; tableS8a/b = S12; tableS9 = S3; figS2/S3/S4 = Fig. S5/S4/S3). As legendas das Tabs. S6 e S12 citam esses nomes | R2-2.1 |
| C25 | Suplementar Tab. S14 | Conferir se o corpo da tabela entrou (na leitura só aparece a legenda) | R2-5.5 |

Números conferidos e consistentes entre texto, tabelas e carta: S1, S3, S5 (intervalos), S6 (contagens), S7, S8, S9, S10, S11, S12, S15, S16, S17, S18 e S19; Box 1; abstract e highlights.

## 3. GitHub

PR #9 (floresta protegida) e #11 (Box 1) sem conflito; #10 (G1/G2 v2) e #7 (GA) precisam de merge; #8 (col11 → main) fica para depois do ok. Vou abrir um PR de consolidação para `col11` com tudo junto e uma tabela de correspondência de numeração (C24).
