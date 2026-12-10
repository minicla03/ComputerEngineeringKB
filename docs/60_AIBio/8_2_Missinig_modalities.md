# Missing Modalities

## ViLT

> [Kim et al., (2021) ViLT: Vision-and-Language Transformer Without Convolution or Region Supervision, ICML](https://arxiv.org/pdf/2102.03334)

**Vision-and-Language Pre-training** (**VLP**) models are pre-trained with image text matching and masked language modeling objectives on images and their aligned descriptions, and are fine-tuned on vision-and-language downstream tasks where the inputs involve two modalities.

To be fed into VLP models, image pixels need to be initially embedded in a dense form alongside language tokens; while for image understanding a CNN is involved. The problem is the heavy computation of this CNN.

![Four categories of vision-and-language models](assets/8_2_Missinig_modalities/image-1.png)

Recent work demonstrated that using a simple _linear projection_ of a patch is effective enough to embed pixels before feeding them into transformers.

Based on this, **Vision-and-Language Transformer** (**ViLT**) handles two modalities in a single unified manner in a shallow, _convolution-free_ embedding of pixel-level inputs, reducing the number of parameters nd running time by design.

![ViLT architecture](assets/8_2_Missinig_modalities/image.png)

The initialization are made with the weights of ViT, instead of using BERT weights, to balance the weak visual encoder. 

The input text $t \in \mathbb{R}^{L \times |V|}$ is embedded into $\bar{t} \in \mathbb{R}^{L \times H}$ using a word embedding matrix $T \in \mathbb{R}^{|V| \times H}$ and a positional embedding matrix $T^{\text{pos}} \in \mathbb{R}^{(L+1) \times H}$: $\bar{t} = tT + T^{\text{pos}}.$

The input image $I \in \mathbb{R}^{C \times H \times W}$ is divided into non-overlapping patches of resolution $(P,P)$. The patches are flattened into a sequence $v \in \mathbb{R}^{N \times (P^2 C)}$,  where $N = \frac{HW}{P^2}.$ The flattened image patches are then linearly projected into the $H$-dimensional embedding space using a projection matrix $V \in \mathbb{R}^{(P^2 C) \times H}$, and a positional embedding matrix $V^{\text{pos}} \in \mathbb{R}^{(N+1) \times H}.$ Thus, the image is embedded into $\bar{v} \in \mathbb{R}^{N \times H}.$

The text and image embeddings are then combined with their respective modal-type embeddings $t_{\text{type}}, v_{\text{type}} \in \mathbb{R}^H$:

$$
\tilde{t} = \bar{t} + t_{\text{type}},
$$

$$
\tilde{v} = \bar{v} + v_{\text{type}}.
$$

The two modalities are concatenated to form the initial multimodal
sequence:

$$
z_0 = [\tilde{t};\tilde{v}].
$$

The combined sequence is then processed by a stack of $D$ Transformer layers. At each layer, the representation is contextualized based on the information from both modalities:

$$
z_d = \operatorname{Transformer}_d(z_{d-1}),
\qquad d = 1,\ldots,D.
$$

The final contextualized multimodal representation is therefore $z_D$.

Finally, a pooled representation $p$ of the entire multimodal input is
obtained from the first token of the final sequence. A linear projection $W_{\text{pool}} \in \mathbb{R}^{H \times H}$ followed by a hyperbolic tangent activation is applied:

$$
p = \tanh\left(W_{\text{pool}} z_D^{(0)}\right),
$$

where $z_D^{(0)}$ denotes the representation at the first position of the final contextualized sequence.

The objective is a composition of two factor: image text matching (ITM) and masked language modeling (MLM)

For image text matching, the aligned image is randomly replaced with a different image with the probability of $0.5$. A single linear layer _ITM_ head projects the pooled output feature $p$ to logits over binary class, and we compute _negative log-likelihood loss_ as our ITM loss. A 
**word patch alignment** (**WPA**) compute the **alignment score** between the two modality-specific subsets of the final contextualized representation $z_D$ is computed between the textual subset $z_D|_t$ and the visual subset $z_D|_v$: $z_D|_t \qquad \text{and} \qquad z_D|_v$.

The alignment between the two modalities is measured using the **Inexact Proximal point method for Optimal Transport (IPOT)**. IPOT finds an optimal transport plan between the textual and visual representations, measuring how well the representations of the two modalities are aligned in the shared embedding space.

Instead, he objective of MLM is to predict the **ground-truth labels** of the masked text tokens $t_{\text{masked}}$ from their contextualized representations
$z_D|_{\text{masked},t}$.

The input text $t$ is randomly masked with a probability of $0.15$: $P(\text{mask}) = 0.15$.
The contextualized representations of the masked tokens are then passed to a **two-layer MLP MLM head**:

$$
z_D|_{\text{masked},t}
\longrightarrow
\operatorname{MLP}_{\text{MLM}}
\longrightarrow
\text{logits}.
$$

The MLM head outputs a probability distribution over the vocabulary:

$$
\hat{y}_{\text{masked}}
=
\operatorname{softmax}
\left(
\operatorname{MLP}_{\text{MLM}}
\left(
z_D|_{\text{masked},t}
\right)
\right).
$$

The **MLM loss** is computed as the negative log-likelihood of the correct ground-truth tokens:

$$
\mathcal{L}_{\text{MLM}}
=
-\sum_{i \in \mathcal{M}}
\log
P\left(
t_i \mid t_{\text{masked}}, v
\right),
$$

where $\mathcal{M}$ denotes the set of masked token positions.

## Missing modalities problem

The **missing modality challenge** refers to the difficulty of learning and making robust predictions when one or more expected modalities are absent, incomplete, or unavailable at training or inference time.

Missing modalities occur frequently in real-world systems due to practical, technical, and human factors, and mitigating them is critical for robustness, safety, and fairness.

![Why missing modalities occur and why it matters, by domain](assets/8_2_Missinig_modalities/image-2.png)

The problem can occur in different settings:

1. **Missing modality at training time:** some training samples lack one or more modalities.
2. **Missing modality at inference time:** the model is trained with complete multimodal inputs but must handle missing modalities during deployment.
3. **Intermittently missing modalities:** different samples may be missing
   different modalities.
4. **Partially missing modalities:** only part of a modality is unavailable or corrupted.

### MissRAG: Addressing the Missing Modality Challenge in Multimodal Large Language Models

> [MissRAG: Addressing the Missing Modality Challenge in Multimodal Large Language Models](https://openaccess.thecvf.com/content/ICCV2025/papers/Pipoli_MissRAG_Addressing_the_Missing_Modality_Challenge_in_Multimodal_Large_Language_ICCV_2025_paper.pdf)

MissRAG try to mitigate the problem of missing modalities of MLLMs which is an explored research area.
The idea is to substitute the missing modalities with a candidate retrieved from a prototype pool by querying ase on the available modalities. This is enhanced with tailored prompts to inform model about the absent modality.

The missing scenarios are : Missing Audio (MA), Missing Video (MV), Missing Text (MT), Missing Audio-Video (MAV), Missing Audio-Text (MAT), and Missing Video-Text
(MVT).

![MissRAG prototype pools and prototype retrieval](assets/8_2_Missinig_modalities/image-4.png)

To evaluate the robustness of RAG, one or two modalities are omitted. So for a dataset of $M$ modalities there are $2^M-1$ potentially missing scenarios. Minus one correspond to the case of _complete scenario_.

MLLM process token, and not textual modalities can not be processed as it is. So, a _modality tokes_ are created by employing a modality encoder and a projection module. Then, modality tokens are concatenated to the text token and feed to the LLM.

The MLLM system prompt are designed to allow to MLLM to understand when a modalities is missing and retrive, based on the information available, the optimal candidates for substitution. Informing the model about the input modality status and inducing it to mitigate the missing modality problem with a **Compensation Strategy for Missing Modalities** (**CSMM**) **prompt**.

A _repository prototypes_ for each modalities is built during the training.

To manage different modalities a contrastive backbones, one for each modalities, are used to map them into a share embedding space that pull together similar concepts and push away different ones. This process lead to the creation of distinct cluster where semantically similar instance are grouped closely together.

A retrieved prototype is *not* a reconstruction of the original audio, video, or text.

For the retrieval, the test sample are mapped in the space, the dot product are compute and the top-k highest score are selected as _missing prototypes_.
$k$ is an hyperparameter which determines the number of prototypes retrieved.
Increasing k from 1 to 3 or 5 does not consistently improve results.
Applying PE in the system message performs better than placing it in the user instruction for the tested tasks. MissRAG+PE generally outperforms



