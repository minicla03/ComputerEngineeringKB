# Survival prediction

In the survival analysis we want to predict how much time patient can be survive to tumor.

![Survival prediction](assets/8_1_Survival_prediction/image-86.png){height=50% width=50%}

Even if for a patient (e.g patient 2) we have not a complete clinical history (**censored**) is still useful because we can extract information from what we have.
This problem not predict the exctat date of death, but the number of days/moths/year he could be survived.

The prediction, for each patient, is split in 4 bins, quartiles of the observed death times. For each patient the model outputs **4 logits** represent the probability of surviving for a certain number of days/moths/year.

Passing them through a sigmoid gives the **hazards**:

$$h_k = P(\text{death in bin } k \mid \text{alive at the start of bin } k)$$

Hazards are *conditional* probabilities, so they **do not sum to 1**.

The **survival probability** up to bin $k$ is the product of the probabilities of surviving each bin:

$$S_k = \prod_{j \le k} (1 - h_j)$$

The model is trained by minimizing the **negative log-likelihood with censoring**:

- for uncensored patients, the likelihood of dying in their observed bin;
- for censored patients, the likelihood of surviving at least until their last follow-up.

![Survival prediction](assets/8_1_Survival_prediction/image-87.png){height=50% width=50%}

This bin is sum together to have one risk score. This sum is computing as:
$$\text{risk} = - \sum_i S_i$$

- minus because convert this summation into a risk (of death)
- $\sum_i S_i$ is the area under the survival curve

### Evaluation

More import is the order of who is first to death. To have a ranking a **C-index** (*concordance index*) is used. Model thanks to this metrics learn how to order the patient.

![Evaluation](assets/8_1_Survival_prediction/image-88.png){height=50% width=50%}

The C-index (Harrell's concordance index) looks at pairs of patients and checks whether the model put them in the right order: the patient who died first should have the higher risk score.

- concordant (riskᵢ > riskⱼ): counts 1
- discordant (riskᵢ < riskⱼ): counts 0
- tied risk (riskᵢ = riskⱼ): counts 0.5

This metrics is used to establish how much model is concordant to the order death of patient.

The **Kaplan-Meir estimator** allow to determinate how good model is into separating deathing and surviving patient.

At every death time, multiply by the fraction of the patients still at risk who survive it:

$$S(t) = \prod over deaths up to t of (1 − d_i / n_i)$$

where $d_i$ is the number of deaths at time $t_i$ and $n_i$ is the number of patients still at risk just before $t_i$.

Procedure:

1. Predict a risk score for every test patient.
2. Split at the m edian risk: high-risk and low-risk group.
3. Draw one Kaplan–Meier curve per group with the true times.
4. Log-rank test: could the two curves differ just by chance? p < 0.05 = significant  separation.

![Evaluation](assets/8_1_Survival_prediction/image-89.png){height=50% width=50%}

- Overlapping or crossing curves with a high p-value → no evidence of separation.
- The further apart the curves, the better the model separates the two groups.
- The **high-risk curve must lie below the low-risk curve** (high-risk patients die sooner).

**C-index and KM curves are used together**: the C-index evaluates the ranking, and KM with the log-rank test evaluates group separation.

## MCAT

> [Multimodal Co-Attention Transformer for Survival Prediction in Gigapixel Whole Slide Images](https://openaccess.thecvf.com/content/ICCV2021/papers/Chen_Multimodal_Co-Attention_Transformer_for_Survival_Prediction_in_Gigapixel_Whole_Slide_ICCV_2021_paper.pdf)


The goal is to predict how long a cancer patient will survive using two kinds of data:

- A whole slide image (WSI). This is a digitized pathology slide of tumor tissue. It's huge (gigapixels), so it can't be fed to a neural network in one piece.
- Genomic data. This is a table of molecular measurements, such as gene mutations and expression.

Combining a very large bag of image patches costs a lot of compute. Second, the two data types look nothing alike: a slide is tens of thousands of patches, while genomics is a list of tabular values. Earlier methods usually processed each modality separately and joined them only at the end ("late fusion"). That way, the model never learns which parts of the tissue relate to which molecular signals.


![MCAT architecture](assets/8_1_Survival_prediction/image-5.png)

The tissue is split into non-overlapping 256×256 tiles, and an ImageNet-pretrained ResNet-50 followed by a fully connected layer turns each tile into a feature vector. A slide yields about 15,000 tiles on average, and the largest reach roughly 230,000. While, to avoid to process housands of genes individually, gene are grouped using the Hallmark gene sets, it sorts them into six functional groups: tumor suppression, oncogenesis, protein kinases, cellular differentiation, transcription, and cytokines/growth. Each group gets its own embedding from a fully connected layer.

After embedding, there are two matrices:

- $H_{bag}$, the patch embeddings, with shape $M \times d$. M is the number of patches (often more than 15,000) and $d$ is the feature size (256 in the code).
- $G_{bag}$, the genomic embeddings, with shape $N \times d$. N = 6, one row per functional gene group.

![Genomic-Guided Co-Attention layer and co-attention visualization](assets/8_1_Survival_prediction/image-6.png)

**Genomic-Guided Co-Attention** (**GCA**) use $G_{bag}$ to guide the feature aggregation of $H_{bag}$ to a clustered set of gene-guided visual $\hat{H}_{bag}$.

$$
\begin{aligned}
&\mathrm{CoAttn}_{G \to H}(G, H) = \mathrm{softmax}\left(\frac{Q K^\top}{\sqrt{d_k}}\right) \\
&= \mathrm{softmax}\left(\frac{\mathbf{W}_q G H^\top \mathbf{W}_k^\top}{\sqrt{d_k}}\right) \mathbf{W}_v H \to A_{\mathrm{coattn}} \mathbf{W}_v H \to \widehat{H}
\end{aligned}
$$

For a single genomic embedding $g_n \in G$, the GCA layer scores the pairwise similarity for how much $h_m$ attends to $g_n$ for all $h_m \in H_{\mathrm{bag}}$, written as a row vector $[a_{n1}, a_{n2}, \dots, a_{nm}] \in A_{\mathrm{coattn}}$. These attention weights are then applied element-wise to $H_{\mathrm{bag}}$, which constructs a new WSI-level feature embedding $\widehat{h}_n \in \mathbb{R}^{n \times 1}$ that reflects the biological function of $g_n$.

After co-attention, there are two small sets:

- $\hat{H}$: 6 gene-guided visual concepts, for example "the tissue that looks immune-related."
- $G$: 6 genomic embeddings, for example "this patient's immune-related gene profile."

Two set-based MIL Transformers, one for modalities are used:

- {T_H} models relations among what the tissue looks like in each functional area.
- {T_G} models relations among what the molecular profile says.

This kind of Transformers are based on **permutation invariance principle**: shuffle the inputs, and the output stays the same. To do this, positional encoding must be drop. Self-attention is naturally order-agnostic. Transformer $T_h$ learns interactions between concepts.

After the Transformer a **gated attention pooling** is apply:

1. A small network gives each token a score.
2. A softmax turns the scores into weights that sum to 1.
3. The output is the weighted sum of the tokens.

Then, the two vectors are concatenated and passed through FC layers to estimate a hazard. The hazard is the patient's risk over time, which is how survival models are usually framed.

### MCAT: AiMAGELab modification

![Pre-Gate co-attention block](assets/8_1_Survival_prediction/image-7.png)

The Pre-Gate modifies the computation of the attention scores to mitigate the effect of noisy interactions between different modalities.

In standard cross-attention, the attention matrix is computed as
$$
A = QK^\top,
$$ and the attention scores are obtained by applying the softmax function:
$$
S =
\operatorname{softmax}
\left(
\frac{QK^\top}{\sqrt{d}}
\right).
$$
The Pre-Gate introduces an additional probabilistic weighting mechanism. Rather than directly using $A$, it computes its expectation by weighting each interaction according to the probability that it contains useful information for the downstream task:
$$
A\,P(A),
$$
where \(P(A)\) represents the probability that a given interaction is informative.

If $$P(A)=0$$, the interaction is considered noisy and is therefore suppressed:
$$
A\,P(A)=0.
$$
Conversely, if $P(A)=1$ the interaction is considered useful and is fully retained:
Assuming that \(Q\) and \(K\) are independent, since they originate from different modalities (e.g., WSIs and genomic data), the probability of their interaction can be factorized as
$$ 
\begin{aligned}
A\,P(A)
&=
QK^\top P(QK^\top)\\
&=
QK^\top P(Q)P(K^\top).
\end{aligned}
$$
For features that can take both positive and negative values, the probability terms are estimated using a normalized hyperbolic tangent:
$$
P(Q)P(K^\top)
=
\frac{
\tanh(Q)\tanh(K^\top)+1
}{2}.
$$
Therefore, the modified attention scores are computed as
$$
\boxed{
S =
\operatorname{softmax}
\left(
\frac{QK^\top}{\sqrt{d}}
\odot
\frac{
\tanh(Q)\tanh(K^\top)+1
}{2}
\right)
}
$$
where \(\odot\) denotes element-wise multiplication.

The resulting formulation allows the model to down-weight potentially noisy cross-modal interactions before the softmax operation, while preserving interactions that are likely to contain useful information.
Contextual Attention Gate
The Contextual Attention Gate (CAG) is designed to improve the quality of the multimodal representation and reduce uncertainty introduced by the cross-attention mechanism.

The CAG consists of two complementary components:

1. Gated Features (\(G\)), which combine the original query representation with the attended representation;
2. Information Features (\(E\)), which encode information associated with the cross-modal interaction.
Let \(Q_m\) denote the query representation of modality \(m\), and let \(\hat{Q}_m\) denote its cross-attended representation. The gated features are computed as
$$
G_m =
\operatorname{ReLU}
\left(
W_{G_m}^{h}\hat{Q}_m
+
W_{G_m}^{q}Q_m
+
b_{G_m}
\right),
$$
while the information features are obtained through
$$
E_m =
\operatorname{ReLU}
\left(
W_{E_m}\hat{Q}_m
+
b_{E_m}
\right).
$$
The two representations are then normalized and combined through element-wise multiplication:
$$
\boxed{
C_m =
\operatorname{Norm}(E_m)
\odot
\operatorname{Norm}(G_m)
}
$$
where \(\odot\) denotes the Hadamard (element-wise) product.

Thus, \(G_m\) determines which information should be retained, using the original query as contextual guidance, while \(E_m\) captures the information introduced through the cross-modal interaction. Their combination produces the final contextualized representation \(C_m\).

## SurvPath

Integrating whole-slide images (WSIs) and bulk transcriptomics for predicting patient survival can improve understanding of patient prognosis. The main problem is the different nature of data.

![SurvPath](assets/8_1_Survival_prediction/image-90.png){height=50% width=50%}

**SurvPath** propose a way to combine this information, author propose to:

- tokenzing gene according to establish **biological pathway** that are gene set involved in a particular biological process. They constitute appropriate basic reasoning unit for interpretability.
- fuse patch embedding and patway token in a arly fusion manner before to compute attention with Trasformer.

_Transcriptomics data_ are grouped in 331 biological pathway. Transcriptomics can be seen as tabular data and so to extract token are fed to a sparse MLP that map genes $g \in \R^{N_g}$ to token $x \in \R^{N_pd}$ reshaped to $X \in \R^{N_p \times d}$

_WSI_ after the classic preprocessing (removing background, magnification, patching) are feed to a pretraied feature extractor for map each patch into a patch embedding.

_Transcriptomics data_ and _WSI_ have different dimension and before to feed into trasformer are pass to a learnable linear net to reshape them with the same dimensionality.

Two representation are concatenated resulting in $(N_H + N_P)$ tokens of dimensions $d$, and denoted as $X \in \R^{(N_H + N_P) \times d}$. The attenton is compute are between:

- pathwa to pathway, and vice vers;
- pathway→patch e patch→pathway;
- patch to patch

Path to path attention is excluded due to expensive computational cost, that required a lot of memory, and because they are not essential for the prediction.

To avoid the attention computation, the matrix that encode the self attention patch to patch are set to $- \infty$. SO, after the softmax this attention term is zero.

This formulation can be seen as a sparse attention pattern [4] on a multimodal sequence, where sparsity is imposed between patch tokens

After passing $\hat{\mathbf{X}}^{\text{Att}}$ through a feed-forward layer with layer normalization, we take the mean representation of the post-attention pathway and patch tokens, denoted as $\bar{\mathbf{x}}_{P}^{\text{Att}}$ and $\bar{\mathbf{x}}_{H}^{\text{Att}}$ respectively, and concatenate them to obtain one representation $\bar{\mathbf{x}}_{att} \in \R^{2d}$.

Passing it to a classifier predict the probability of patient survival.

This model allow also to derive the interpreatbility of model prediction. 

For the trascriptomics data appling a Integrate Gradient are able to indentify the influence of pathways and genes, resulting in a score describing the degree to which each pathway, respectively gene, contributes to predicting the risk.

- A negative IG score corresponds to a pathway/gene associated with a lower risk
- positive IG score indicates an association with a higher risk

Same process for the histology data. Instead, cross-modal attention enables building heatmaps correlating a pathway and corresponding morphological features.

## TANGLE - TrANscriptomics-Guided sLidE representation learning

Combined WSI with gene expression profile guide splide reprentation learning into a slide-expression allowing model, using gene expression data to recognize disease state, predictive cancer subtype, drug toxicit etc.

This is possible because histology slide (S) and corresponding expression data (E) provide different views of the same underlying biological processes: gene expression forms a highly detailed molecular description of tissue, with as many descriptors as there are transcriptomic measurements, despite of lacking spatial information. histology slides offer a finely detailed spatial representation of the tissue but with only two markers, namely, the hematoxylin and eosin combination represented as RGB channels.

![TANGLE - TrANscriptomics-Guided sLidE representation learning](assets/8_1_Survival_prediction/image-91.png){height=50% width=50%}

TANGLE work like CLIP, so it is train in contrastive learning matter where S and E are aligned during training process. TANGLE is formed by encoder:

- _vision encoder_ that take patches from WSI and projected them using _AB-MIL pooling module_ into a slide embeddings.
- a _gene expression encoder_, a text encoder, that combines transcriptomic measurements into an expression embedding using a MLP

The embeddings space from two branch have to be align. This is done with a contrstive symmetric cross-modela contrastive loss (same of CLIP).

At infernce time, gene expression encoder is dropped out, so are used only to guide the trainging. 
