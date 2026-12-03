# Slide-level Foundation Model

CONCH and UNI resolve the problem of extracting from image and text information about from pathology data.
UNI and CONCH produce one representation for tile or ROI and in this way question at slide level can not have a response.

Shoud need a task-specific aggregator that pools tile mebeddings into a slide representation trained from scratch for each possible question.

CONCH can not be reused because the top-k score per class is averaged and the highest score class win. We have only a label that can not be reused ad tile is evaluated separatly from the other.

We need a foundation model that reasons over the entire set of tiles and returns a  general-purpose slide embedding reusable for any downstream task.

In this way, we have not need to train a MIL aggregator for each task but one slide-level encoder pretrained on a large scale dataset that can be use for a large amount of tasks fine tuning it correctly on data task.

![Slide-level Foundation Model](assets/7_Slide-level_Foundation_Model/image-74.png){height=50%}

## TITAN

**TITAN** (**Transformer-based pathology Image and Text Alignment Network**) is a multiodal WSIs foundation model pretrained via self-supervised learning and vision.language alignment with pathologiy report.

TITAN is trained on _Mass-340k dataset_ with ore of 335.000 WSI of 20 type of tissue and different coloration protocol. For text, _PathChat_ is used to extract from patholgy report, caption for the aligment.

TITAN have three stage of pretraining:

1. Vision-only pre-training — iBOT
2. ROI-caption pre-training — CoCa
3. WSI-report pre-training — CoCa

### Vision-only pre-training

![Vision-only pre-training](assets/7_Slide-level_Foundation_Model/image-76.png){height=50% width=50%}

A _patch encoder_ extract from the WSI the patch that are used to train _iBOT_ to learn  how tissue is organised, both locally and globally. This steps produce **$TITAN_V$**.

1. The WSI is divided into 512×512 patches at 20×.
2. Each patch is encoded by the frozen CONCHv1.5 patch encoder into a 768-d vector.
3. Each vector is placed at its patch’s (row, column) position, which gives a 2D grid of features: $[H, W, 768]$.

![Vision-only pre-training](assets/7_Slide-level_Foundation_Model/image-77.png){height=50%}

The 2D grid is the training unit that are used to train iBOT.

From each image of the batch, 10 local views and 2 global views are extracted.

- Student receives 2 masked global views + 10 local views.
- Teacher receives 2 global views.

$ℒ_𝑴𝑰𝑴$ is applied only between global views, since only global views are masked.

To tame the computational complexity caused by long and variable input sequences, training is performed on regions of interest of $8,192 × 8,192$ pixels, not on entire slides.
A different ROI is sampled at every epoch: the sampling itself acts as a data augmentation.

At inference, the model is applied to the whole slide.

This lead to the problema that a WSI is more longer that ROI and _absolute positional encodings_ cannot _extrapolate_ to longer sequences bigger that what it have seen in trainin.

!!!note Extrapolation
    Extrapolation is a model’s ability to continue performing well as the number of input tokens at inference increases beyond the number of tokens seen during training.

A solution is **ALiBi** (**Attention with Linear Biases**).

![Vision-only pre-training](assets/7_Slide-level_Foundation_Model/image-79.png){lenght=50% width=50%}

ALiBi do not add position embeddings at any point in the network. The only
modification is after the query-key dot product, where a static, non-learned bias is added. ALiBi has an _inductive bias_ towards recency; it penalizes attention scores between distant query-key pairs, with the penalty increasing as the distance between a key and a query grows.

Tiles generally encouraged to attend more strongly to each other than distant ones, helping the model capture spatial tissue context.

Factor $m$ is a head-specific slope fixed before training.

Differently from the original paper, that use casual language model, TITAN encoder is bidirectional.
In TITAN, the input is a two-dimensional grid, so the distance between two tokens is the Euclidean distance between their grid coordinates.

The differentheads increase their penalties at different rates, depending on the slope magnitude.

### ROI-caption pre-training and WSI-report pre-training

This steps give $TITAN_V$ ability to understande language, text using CoCA, integrating two type of scale information:

- Stage 2: synthetic captions detailing local tissue patterns at the ROI level, from which the model learns fine-grained morphology.
- Stage 3: pathology reports at the slide level, from which the model learns whole-slide representations.

For **ROIs ↔ synthetic captions** text paired with whole slides is scarce and coarse and it is not descriptive enough.

**PathChat**, a multimodal generative pathology assistant looks at each ROI and writes a morphological description. The generated captions describe morphology and local patterns, enabling the model to learn fine-grained features.

But the problem is PathChat can not ingest $8,192 × 8,192 px$ image. ROIS is split into 64 patches, which are clustered into 16 groups using K-means. PathChat receives one random patch per group, covering the morphological variety of the ROI.

During training, TITAN encoder takes the ROI’s feature grid, and CoCa aligns it with its caption using both losses.

![ROI-caption pre-training and WSI-report pre-training](assets/7_Slide-level_Foundation_Model/image-81.png){lenght=50% width=50%}

What model learn is a fine-grained visual vocabulary. Regions with similar morphology move close to the text that describes that morphology. It also works as a bridge: the model learns language at the scale it already knows from stage 1 (regions) before moving to whole slides.

For **whole slides ↔ pathology reports**, the image input is now the whole slide’s feature grid, much bigger than an ROI.
The global slide embedding is aligned with the report embedding, and the decoder learns to generate the report from the slide.

Model lear slide-level diagnostic concepts and clinical terminology, such as the diagnosis, grade and organ. These depend on the slide as a whole, not on any single region.

![ROI-caption pre-training and WSI-report pre-training](assets/7_Slide-level_Foundation_Model/image-82.png){lenght=50% width=50%}

Once stage 3 is done, the image and text spaces are shared, which enables:

- Zero-shot classification: encode the slide, encode prompts such as “a whole-slide image of lung adenocarcinoma” (usually averaging several prompt templates per class), and pick the class with the highest cosine similarity. This is native slide-level zero-shot, without CONCH’s top-K heuristic.
- Cross-modal retrieval: slide → report and report → slide.
- Report generation: the decoder writes a draft report directly from the slide.
- Better slide embeddings in general: the language supervision organizes the embedding space. It is why TITAN separates organs more clearly than TITAN-V in your deck’s UMAP.

![ROI-caption pre-training and WSI-report pre-training](assets/7_Slide-level_Foundation_Model/image-83.png){lenght=50% width=50%}

At inference time iBOT heads, PathChat, e ROIs are discarted and only CONCH and slide encodere are keept.

## LongNet

Processign long sequence is computationally expensive because model should have a large memory and receptive file to capture more pattern, and having more context to process should have ore memory to consider also the past data.

First solution could be RNN, but the main problem is the traing process is not parallizable; attention mechanism of Transformer is better but the  computational complexity grow in a quadratic way.

To address all this problem, **LongNet** propose a _dilated attention_ to expand esponentially the receptive field, computed in a _linear computation complexity_ and a _logarithm dependency_ between any two tokens in a sequence.

Instead of computing attention between al possible combinations of input tokens, we allow information flow only between some sets of tokens.

The core idea is to allow full information flow in _small local windows of tokens_, and to let global information sharing thanks to dilated attention mechanisms on big windows. This results in an approximation of the full attention
mechanism, and scales well on long sequences retaining a good model expressivity.

The sequence is divided in block of lenght $\ell$. _Local Token Selection_ is computed as:

$$
L_i(\ell)
=
\left\{
j \;\middle|\;
\left\lfloor \frac{j}{\ell} \right\rfloor
=
\left\lfloor \frac{i}{\ell} \right\rfloor
\right\}
$$

So every token can computed the attentio with all token belonging the same block.

But using a small local windws long-range dependencies are lost because block don't communicate directly with the other like in full attention mechanism. In this information flow are local to the block and don't capture global context.

_Dilated Attention_ can resolve this problem. Choosing a stride factor $s$ and offset $o \in\{0,\ldots,s-1\}$ model can consider also the informatio belonging to other blocks

$$
S_i(\ell,s,o)
=
\left\{
j \;\middle|\;
\left\lfloor \frac{j}{\ell} \right\rfloor
=
\left\lfloor \frac{i}{\ell} \right\rfloor
\right\}
\cap
\left\{
j \;\middle|\;
j \bmod s = i \bmod s = o
\right\}
$$

Strided token selection is useful to allow information flow between a subset of tokens in blocks bigger than the local ones, with a trade-off between performance and computational complexity. Blocks don’t overlap with each other.
To model global context over the entire sequence, a block spanning the whole input length must be defined.

LongNet use more attention patter with different parameter, but combining this pattern the computational complexty grown logaritmically.

![LongNet](assets/7_Slide-level_Foundation_Model/image-70.png){lenght=50% width=50%}

In this way attention is computed for all tokens, but to saving computational resources the attention should compute only for tokens that are allowed to interact.

For each pattern, for each attention matrixs are kept only  the index of selected tokens to compute the attention. This is called _Gathering Selected Tokens_.

$$
\operatorname{Attention}(Q',K',V')
=
\operatorname{softmax}
\left(
\frac{Q'K'^{T}}{\sqrt{d}}
\right)V'
$$

where:
$$
Q' = \operatorname{Gather}(Q,I) \\
K' = \operatorname{Gather}(K,I) \\
V' = \operatorname{Gather}(V,I) \\
I \text{ contain the index of selected token}
$$

![LongNet](assets/7_Slide-level_Foundation_Model/image-71.png){lenght=50% width=50%}

After a **scatter operation** is used to bring back to the original position the output of attention. Not selected token are filled with null vector.

Each patter produce an output of same lenght of sequence $O_p\in\mathbb{R}^{N\times d}$.
Concatenate the two restored blocks along the token dimension: $𝑂 = Concat(𝑂^{(0)},𝑂^{(1)})$

At the end we have more output or attention pattern and these are combined computing a weighted summation:

$$
O_i
=
\sum_{p=1}^{P}
\alpha_{p,i}O_{p,i}
$$

where:

$$
\alpha_{p,i}
=
\frac{
\exp(s_{p,i})
}{
\sum_{q=1}^{P}\exp(s_{q,i})
}
$$

that are normalized during softmax. So in this way every token can combine different information between different level of context.

The same can be done with multi head attention.

## GigaPath

_WSIs_ are high resolutio image and are computationally expensive to process and existing models treat each image tile as indipendent sample. MiL have limitation on capturing complex global pattern. A challenge is to design model able to capture local and global pattern.

**GigaPath** is vision trasformer for pretraining gigapixel pathology slides. To scale on large image tiles, GigaPath use LongNet attention.

GigaPath was pre-trained on **Prov-Path**, a private dataset from the Providence health system in the US. It contains WSIs covering 31 major tissue type.

The WSIs are preprocessed before. WSIs is magnified of a factor of 20 and then Otsu thresolding is applied to filter the background from the tissue.

The tissue is divided in $256 \times 256$ non overlapping tiles. Tiles with an occupancy value of less than 0.1, determined by the Otsu algorithm, were discarded to focus on tissue-covered regions.

![GigaPath](assets/7_Slide-level_Foundation_Model/image-72.png){lenght=50% width=50%}

This sequence are feeded to GigaPath that are formed by:

- tile-level encoder, that capture local feature
- slide-level encoder, that capture global feature that its attention mechanism that allow to looking at other region of tissue and build more _contextualize embeddings_

The **tile-level encoder** is formed by a _Vision Trasformer_ using with a DINOv2-pretrained tile encoder extracts an embedding from each tile using its [CLS] representation.

GigaPath uses two-stage pretraining.

- Stage 1: The tile encoder learns visual 
representations from individual tiles using DINOv2.
- Stage 2 (masked autoencoder strategy):
    - The tile encoder remains frozen.
    - 75% of the tile embeddings are masked, while the remaining 25% are passed to the LongNet slide encoder.
    - A reconstruction decoder predicts the masked embeddings.
    - Training maximizes their cosine similarity to the original embeddings, encouraging the encoder to learn relationships between tissue regions.
  
!!!warning 
    - After training, only the LongNet encoder is retained for downstream prediction; the reconstruction decoder is omitted from the released model weights.
    - At inference there is no masking: all N tiles go through the encoder.
    - The contextualized embeddings are then pooled (average pooling or a MIL layer) into a single slide vector for downstream tasks.


After embedding are produce by DINOv2, 2D positional embedding are produce addiing to them a vector computer as:

- Each tile has pixel coordinates (x, y), which are converted to grid indices
    $$u = x/256, v = y/256$$
- for each coordinate a sine and cosine PE is computed:
  $$PE(q) = [sin(qω_k), cos(qω_k)] with ω_k = 10000^{(−4k/d)} \\ p(u, v) = Concat(PE(u), PE(v)) ∈ \R^d$$

It matters because once tokens are removed in the next step, position is the only way the model knows where the remaining tiles sit in the slide.

Mask 75% of the tile tokens and remove them from the slide-encoder input. The slide-encoder therefore processes only the remaining 25%, reducing memory use. The LongNet slide encoder therefore processes only the visible 25%. The encoder’s sequence is 4× shorter, which cuts memory and compute sharply. That matters when a slide has thousands of tiles.

Restore the encoded visible tokens to their original positions and insert _mask tokens_ (learnable vector) at the missing positions, forming the slide-decoder input. The full-length sequence $[N, d_{model}]$ is now the input to the decoder.

Optimize cosine similarity between predictions and original embeddings at the masked positions.

The prediction is compared with the original tile embedding saved in Step 1, using cosine similarity:

$$ℒ = (1/|M|) · Σ_{j∈M} ( 1 − (ẑ_jᵀ z_j) / (‖ẑ_j‖ ‖z_j‖) )$$

- M is the set of masked positions, z_j the original embedding and ẑ_j the reconstruction.
- Only masked positions count. Reconstructing visible tokens would be trivial, because the model already saw them.
- Cosine similarity rewards matching the direction of the embedding, its semantic content, rather than its exact magnitude.
- Gradients flow into the decoder and the LongNet encoder. The tile encoder stays frozen.

### DownStream tasks

If enough labels are present we can use the model on downstrem tasks.

- The tile encoder stays frozen
- The LongNet slide encoder is finetuned together with a small head, for example ABMIL or a linear layer on pooled tokens.

Otherwise, we skip the slide encoder entirely and train ABMIL/CLAM/TransMIL directly on the 1536-dimensional tile embeddings.
If the slide encoder is kept frozen:

- global average pooling over the token
dimension
- or a shallow MIL layer (trained from scratch) both can produce a single vector representation of the slide.