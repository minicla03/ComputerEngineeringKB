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


## gggg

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
