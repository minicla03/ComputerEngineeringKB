# Multimodal Learning

!!!note Definition
    Multimodal Learning aims to design computer agents with intelligent capabilities such as understanding, reasoning, and learning through integrating multiple communicative modalities, including linguistic, acoustic, visual, tactile, and physiological messages.
        ![Multimodal Learning](assets/8_Multimodal_learning/image-95.png){height=50%} 

A **modality** is a eay in which natral phenomenon is perceived, like, speech, text, images, video, and also information that came from sensors. **Raw modalities** are that data came from sensor or instruments; while **abstract modalities** are that farther awy from sensor like language extracted from speech recordings, objects detected from images, or even abstract concepts like sentiment intensity and object categories.

So, when we work with modalities, we work with **heterogeneus data** that describe the same observation but in different way and carry out different meaning and information. The presence of shared information is often in contrast to _unique information_ that exists solely in a single modality.

![Multimodal Learning](assets/8_Multimodal_learning/image-92.png){height=50%}

Modalities are note indipendent each other but **interconnected** that mean they both _connected_, due to complementary informarmation, and _interact_ in different ways when they are integrated for a task.

Modalities can be _connected_ thanks to a **statistical association** and **semantic association**.

**Statistical association** exists when the values of one variable relate to the values of another. Statistically, this could lead to correlation - the degree in which elements are linearly related, or other non-linear associations. From a data-driven perspective, discovering which elements are associated with each other is important for modeling the joint distributions across modalities during multimodal representation and alignment.
**Statistical dependence** goes deeper than association and requires an understanding of the type of statistical dependency between two elements.
While statistical association can be estimated purely from data, understanding the nature of statistical dependence requires some knowledge of the elements and their underlying relationships.

**Semantic correspondence** can be seen as the problem of ascertaining which elements in one modality share the same semantic meaning as elements in another modality. **Semantic relations** means understand, not only the sharing the same exact meaning, but also the nature of the relationship between two modality elements, such as semantic, logical, causal, or functional relations.

![Multimodal Learning](assets/8_Multimodal_learning/image-93.png){height=50%}

Instead, _interactions_ means undestand how modalities interact to give rise to new information when integrated together for a task inference.

!!!warning Observation
    Connections _exist_ within multimodal data itself, whereas interactions only arise when modalities are _integrated_ and _processed_ together to bring a new response.

Multimodal interaction can be analyzed from **three complementary perspectives**:

1. **Interaction Information – What information is combined?**  
   This describes the relationship between the information provided by different modalities. Interactions can be **redundant**, when modalities provide overlapping or shared information, or **non-redundant**, when they provide complementary, unique, or **synergistic** information. Synergy occurs when useful information emerges only from combining the modalities and cannot be obtained from either modality alone.

2. **Interaction Mechanics – How are modalities combined?**  
   This describes the functional mechanism used to integrate the modalities. Interactions can be **additive** (e.g., combining representations through summation), **non-additive**, or **non-linear** (e.g., through neural networks or attention mechanisms). From a semantic perspective, interactions can also be **logical, causal, or temporal**, depending on the relationship between the information sources.

3. **Interaction Response – What effect does the interaction have?**  
   This examines how the model's output changes when multiple modalities are used compared with each modality individually. **Equivalence** occurs when the multimodal response is essentially the same as a unimodal response. **Enhancement** occurs when combining modalities improves confidence or performance, even when they contain largely redundant information. **Modulation** occurs when one modality changes or influences the interpretation of another. Finally, **emergence** occurs when the multimodal combination produces a new response or information that cannot be obtained from either modality independently.

![Multimodal Learning](assets/8_Multimodal_learning/image-94.png){height=50%}

## Core Technical Challenges

Building onthese three core principles, the core technical challenges in multimodal research: representation, alignment, reasoning, generation, transference, and quantification.

Most challenges are interconnected, hence is difficult to study them in perfect isolation from the others. For example, representation learning is often a prerequisite for alignment, reasoning, and generation. Alignment is often a prerequisite for reasoning and generation. Reasoning is often a prerequisite for transference. Quantification is often a prerequisite for all other challenges.

1) **Representation** studies how to represent and summarize multimodal data to reflect the heterogeneity and interconnections between individual modality elements.
2) **Alignment** aims to identify the connections and interactions across all elements.
3) **Reasoning** aims to compose knowledge from multimodal evidence usually through multiple inferential steps for a task.
4) **Generation** involves learning a generative process to produce raw modalities that reflect cross-modal interactions, structure, and coherence.
5) **Transference** aims to transfer knowledge between modalities and their representations.
6) **Quantification** involves empirical and theoretical studies to better understand the multimodal learning process.

### Representation

![Representation](assets/8_Multimodal_learning/image-96.png){height=50% width=50%}



##

One patient can have many view in which can be analized and all of this can be combine together, or feed together in a model to extract more contexualize information about them.

Each modality is a partial and noisy view of the same concept: combining them can recover information that no single view carries.

![Representation](assets/8_Multimodal_learning/image-84.png){height=50% width=50%}

Having different kind of information is challenging because data are:

- heterogeneuos format
- **missing modalities**, some kind of information are more rare, so model non always see all the modalities. So, model must be build to be robust
- **modality imbalance** some modalities are more informative or more abundant, and the model may rely on them and ignore the others.
- **aligniment**,  we need to know which parts of one modality correspond to which parts of another (e.g. which genes relate to which tissue regions).

There are many fusion strategy:

- **early fusion**, input are fused before to feed to the one single model
- **intermediate fusion**, embedding obtain from each encoder are fused and this is the prediction
- **late fusion**, prediction are fused at the end. This method is less used because fused at the end do not allow model to explor more patter and discover more relathionship if fused at the begging or in intermediate part of model.

![Representation](assets/8_Multimodal_learning/image-85.png){height=50% width=50%}

There are two paradigms:

- **supervised multimodal fusion** is trained end to end with labels, and all the modalities used in training are needed at inference time.
- **multimodal representation learning** are pretrained on paired data without task label, the second modality only guides training and at inference time only one modality are used.

## Survival prediction

In the survival analysis we want to predict how much time patient can be survive to tumor.

![Survival prediction](assets/8_Multimodal_learning/image-86.png){height=50% width=50%}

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

![Survival prediction](assets/8_Multimodal_learning/image-87.png){height=50% width=50%}

This bin is sum together to have one risk score. This sum is computing as:
$$\text{risk} = - \sum_i S_i$$

- minus because convert this summation into a risk (of death)
- $\sum_i S_i$ is the area under the survival curve

### Evaluation

More import is the order of who is first to death. To have a ranking a **C-index** (*concordance index*) is used. Model thanks to this metrics learn how to order the patient.

![Evaluation](assets/8_Multimodal_learning/image-88.png){height=50% width=50%}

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

![Evaluation](assets/8_Multimodal_learning/image-89.png){height=50% width=50%}

- Overlapping or crossing curves with a high p-value → no evidence of separation.
- The further apart the curves, the better the model separates the two groups.
- The **high-risk curve must lie below the low-risk curve** (high-risk patients die sooner).

**C-index and KM curves are used together**: the C-index evaluates the ranking, and KM with the log-rank test evaluates group separation.

## SurvPath

Integrating whole-slide images (WSIs) and bulk transcriptomics for predicting patient survival can improve understanding of patient prognosis. The main problem is the different nature of data.

![SurvPath](assets/8_Multimodal_learning/image-90.png){height=50% width=50%}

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

![TANGLE - TrANscriptomics-Guided sLidE representation learning](assets/8_Multimodal_learning/image-91.png){height=50% width=50%}

TANGLE work like CLIP, so it is train in contrastive learning matter where S and E are aligned during training process. TANGLE is formed by encoder:

- _vision encoder_ that take patches from WSI and projected them using _AB-MIL pooling module_ into a slide embeddings.
- a _gene expression encoder_, a text encoder, that combines transcriptomic measurements into an expression embedding using a MLP

The embeddings space from two branch have to be align. This is done with a contrstive symmetric cross-modela contrastive loss (same of CLIP).

At infernce time, gene expression encoder is dropped out, so are used only to guide the trainging. 
