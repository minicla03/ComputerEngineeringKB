# BERT

> [BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding*, NAACL 2019](https://arxiv.org/abs/1810.04805)

BERT (**B**idirectional **E**ncoder **R**epresentations from **T**ransformers) is a language representation model. It is pre-trained on unlabeled text so that each token's representation draws on context from both its left and its right, in every layer. Earlier pre-trained language models were **unidirectional**. The authors argue that this limits the representations, especially for token-level tasks such as question answering, where context from both sides matters.

BERT is a multi-layer **bidirectional Transformer encoder**, identical to the original Transformer, but uses _full (bidirectional) self-attention_.

![Causal vs bidirectional self-attention](assets/BERT/image.png)

One input sequence holds either a single sentence or a pair, such as question + passage. In the paper a "sentence" means any span of contiguous text, not a linguistic sentence.

- **WordPiece** tokenization with a 30,000-token vocabulary. Rare words split into sub-words marked with ## (playing → play ##ing).
- **`[CLS]`** is always the first token. Its final hidden state, C ∈ R^H, serves as the aggregate sequence representation for classification.
- **Sentence pairs** are packed into one sequence and separated by `[SEP]`. A learned **segment embedding** marks each token as part of sentence A or sentence B.
- **Position embeddings** are learned, up to 512 positions.
- **Notation:** C = final hidden vector of `[CLS]`; Tᵢ ∈ R^H = final hidden vector of the i-th token.

![BERT input as the sum of token, segment and position embeddings](assets/BERT/image-1.png)

Each position's input is the element-wise sum of three vectors. The segment embedding is the only thing that tells the model which sentence a token belongs to.

BERT is pre-trained on two unsupervised tasks at the same time. The total loss is the sum of the MLM and NSP losses.

## Task 1: Masked Language Model (MLM)

- Pick **15%** of the WordPiece tokens in each sequence at random, then predict the original token with a softmax over the vocabulary (cross-entropy loss). Only the masked positions are predicted, not the whole input as in a denoising autoencoder.
- **Problem:** the `[MASK]` token never appears during fine-tuning, which creates a mismatch between pre-training and fine-tuning.
- **Fix (the 80/10/10 rule)**. For each chosen token:
  - 80% of the time it is replaced with `[MASK]` (my dog is hairy → my dog is $[MASK]$);
  - 10% of the time it is replaced with a random token (→ my dog is apple);
  - 10% of the time it is left unchanged (→ my dog is hairy), which biases the representation towards the actual word.
- The encoder does not know which words it will be asked to predict or which were replaced. So it must keep a contextual representation of *every* token.
- Random replacement affects only 1.5% of all tokens (10% of 15%), so it does not seem to harm language understanding.

![Masked Language Model pre-training](assets/BERT/image-2.png)

## Task 2: Next Sentence Prediction (NSP)

- **Goal:** learn relationships between two sentences, which language modelling does not capture directly. QA and NLI both depend on this.
- Build pairs (A, B): **50%** of the time B really follows A (label `IsNext`); 50% of the time B is a random sentence from the corpus (`NotNext`).
- The prediction uses the final hidden vector C of the `[CLS]` token.

![Next Sentence Prediction pre-training](assets/BERT/image-3.png)

## Fine-tuning

Fine-tuning is simple: plug in the task's inputs and outputs, then train *all* parameters end to end. Compared with pre-training it is cheap.

Self-attention over a concatenated pair (A, B) already performs *bidirectional cross-attention* between the two sentences. So there is no need for the separate encode-then-cross-attend step that earlier models used.

| Task type | Input | Output used |
| --- | --- | --- |
| Sentence-pair classification (MNLI, QQP, QNLI, MRPC, RTE) | Sentence A + sentence B | `[CLS]` vector C → classification layer |
| Single-sentence classification (SST-2, CoLA) | Sentence A + empty B | `[CLS]` vector C → classification layer |
| Question answering (SQuAD) | Question + passage | Token vectors Tᵢ → start/end of the answer span |
| Token tagging (NER) | Sentence | Each token vector Tᵢ → label for that token |

**Classification head.** The only new parameters are a matrix $W \in R^{(K \times H)}$, where K is the number of labels. The loss is the standard classification loss:

$$\log\big(\mathrm{softmax}(C W^{\top})\big)$$
