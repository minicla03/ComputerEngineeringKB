# OXA MISS: Optional Cross-Attention Model for Incomplete Modality Integration of Whole Slide Images and Transcriptomics

> - [OXA-MISS: A Robust Multimodal Architecture for Chemotherapy Response Prediction under Data Scarcity](https://proceedings.mlr.press/v316/miccolis26a.html)
> - [OXA-MISS code](https://github.com/AI-BioInformatics/OXA-MISS)

Leveraging on the histological feature and molecular data which provide a global view of gene expression and tissue morphology, we can predict the chemotherapy response of breast cancer patients and predict also the survival rate of patients.

However, the tumor heterogeneity, data scarcity and missing modalities make more challenging this objective.

OXA-MISS is a a model for chemotherapy response prediction designed to handle missing modal. So, it is a multimodal architecture that integrate information from WSI and transcriptomics data.

![OXA-MISS architecture](assets/8_2_OXA_MISS/image-8.png)

The characteristics of OXA-MISS is its _optional cross-attention_ mechanism that allow to manage both multimodal input and unimodal input within a share latent space.

After projected the patch embeddings ($N_p \times 1024$) and transcriptomics embeddings ($N_g \times G_i$) using a separate FC nets the resulting embeddings $[N_p \times \textit{inner\_dim}]$, $[N_g \times \textit{inner\_dim}]$ are use to compute the cross-attention to capture the interactions between the two modalities. The optional cross attention formulation is:
$$\hat{X_m} = X_m + \mathcal{I_{avail}}(X_n) \cdot XA(X_m, X_n, X_n)$$
where:

- $X_m$ and $X_n$ are the embeddings of query modalities
- $\mathcal{I_{avail}}(\cdot) \in \{0, 1\}$ is the indicator function that equals 1 if modality $X_n$ is available and 0 otherwise.
- XA is the cross-attention: $$XA(Q,K,V) = softmax(\frac{(QW_q)(KW_k)^T}{\sqrt{d}})(VW_V)W_O$$

The _WSI branch_ (the upper one in the image) includes a gating mechanism that selectively minimize the influence of patches considered less informative, thereby enhancing the relevance of the features propagated through the network. Concurrently, a set of learnable _latent queries_ with dimensionality $[N_L, inner\_dim]$ is employed to generate diverse representations of the patch embedding tensor via cross-attention. The _gating scores_ are combined with the cross-attention scores associated with the latent queries via a dot product, resulting in weights that guide the formation of $N_L$ distinct linear combinations of the patch embeddings. The resulting tensor is then flattened into a shape of $[1, N_L \cdot inner\_dim]$ and subsequently projected to a final representation of shape $[1, inner\_dim]$ called WSI embedding.

Instead, the _transcriptomics branch_ (the bottom one) is responsible for generating the transcriptomics embedding tensor. It is obtained by summing the $NG$ individual vector representations each of shape $(1, inner\_dim)$ corresponding to distinct transcriptomics groups. The resulting aggregated tensor has a final shape of $(1, inner\_dim)$.

The WSI and transcriptomics embeddings are combined via element-wise summation into a unified patient embedding. In cases where one modality is unavailable, it is replaced with a neutral tensor that does not alter the result of the summation. This approach ensures that unimodal and multimodal inputs are projected into a shared representation space, thereby reducing the risk of the final fully connected layer, responsible for mapping the patient’s embedding to the $n_out$ output neurons, receiving out-of-distribution inputs. Additionally, this design promotes alignment between the unimodal encoders.