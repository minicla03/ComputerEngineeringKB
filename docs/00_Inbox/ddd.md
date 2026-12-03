```mermaid
graph TD
    subgraph Input_Stream
        Frame_T[Frame Corrente I_t]
        Onset_Buffer[(Onset Frame Buffer I_0)]
    end

    subgraph Encoder_Stage [Shared Backbone - Feature Extraction]
        Shared_Enc[Encoder / Backbone<br/>es. SegFormer / Swin-Unet]
        Feat_T[Feature Map F_t]
        Feat_0[Feature Map F_0]
    end

    subgraph Temporal_Logic [Onset & Expansion Logic]
        Onset_Det{Blood Detection?}
        Sub[Expansion Residual<br/>F_diff = F_t - F_0]
        Motion[Estimation of Flow/Expansion]
    end

    subgraph Decoders [Dual-Task Decoders]
        UNet_Dec[U-Net++ Decoder<br/>Upsampling & Skip Conn]
        Point_Dec[Point Regression Head<br/>Heatmap Generator]
    end

    subgraph Output
        Seg_Mask[Blood Segmentation Mask]
        Source_Point[Arterial Source Localization]
    end

    %% Flussi
    Frame_T --> Shared_Enc
    Shared_Enc --> Feat_T
    
    Feat_T --> Onset_Det
    Onset_Det -- "First Blood detected" --> Onset_Buffer
    Onset_Buffer --> Feat_0
    
    Feat_T & Feat_0 --> Sub
    Sub --> Motion
    
    %% Connessioni ai Decoder
    Feat_T --> UNet_Dec
    Motion --> Point_Dec
    
    UNet_Dec --> Seg_Mask
    Point_Dec --> Source_Point
    
    %% Stile
    style Onset_Buffer fill:#f9f,stroke:#333,stroke-width:2px
    style Sub fill:#fff4dd,stroke:#d4a017,stroke-width:2px
    style Source_Point fill:#ff9999,stroke:#b22222,stroke-width:2px
```