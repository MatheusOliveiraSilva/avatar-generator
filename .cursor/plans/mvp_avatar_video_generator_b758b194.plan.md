---
name: MVP Avatar Video Generator
overview: "Implementar MVP completo: cadastro de avatares com upload/geração de imagens, geração de vídeos com tema e background customizados, progresso em tempo real via WebSocket, e histórico de vídeos gerados."
todos:
  - id: backend-cleanup
    content: Remover CRUD de Voices e ajustar modelos de Agent
    status: completed
  - id: upload-endpoint
    content: Criar endpoint de upload de imagens para avatares
    status: completed
    dependencies:
      - backend-cleanup
  - id: websocket-progress
    content: Implementar WebSocket para progresso em tempo real
    status: completed
    dependencies:
      - backend-cleanup
  - id: gemini-providers
    content: Implementar providers Gemini (roteiro + imagens)
    status: completed
    dependencies:
      - backend-cleanup
  - id: veo-provider
    content: Implementar provider Veo 3.1 para geração de vídeo
    status: completed
    dependencies:
      - backend-cleanup
  - id: langgraph-pipeline
    content: Criar pipeline LangGraph para orquestração do fluxo
    status: completed
    dependencies:
      - gemini-providers
      - veo-provider
  - id: celery-task
    content: Implementar Celery task para processamento assíncrono
    status: completed
    dependencies:
      - langgraph-pipeline
      - websocket-progress
  - id: frontend-layout
    content: Criar layout principal e navegação
    status: completed
  - id: avatar-pages
    content: Implementar páginas de listagem, criação e edição de avatares
    status: completed
    dependencies:
      - frontend-layout
      - upload-endpoint
  - id: video-generation-ui
    content: Criar dialog de geração e tracker de progresso (WebSocket)
    status: completed
    dependencies:
      - avatar-pages
      - websocket-progress
  - id: video-list-ui
    content: Implementar listagem de vídeos gerados com player
    status: completed
    dependencies:
      - avatar-pages
  - id: seed-data
    content: Criar script de seed com avatar Tião
    status: completed
    dependencies:
      - backend-cleanup
  - id: integration-tests
    content: Testar fluxo completo end-to-end
    status: completed
    dependencies:
      - celery-task
      - video-generation-ui
      - video-list-ui
---

# MVP - Avatar Video Generator

## Visão Geral

Criar interface web para cadastrar avatares e gerar vídeos curtos personalizados usando IA (Gemini + Veo 3.1). O usuário acompanha o progresso em tempo real e vê histórico de vídeos.

## Arquitetura do Fluxo

```mermaid
flowchart TD
    User[Usuário] -->|1_Cadastra_Avatar| Frontend
    Frontend -->|2_Envia_dados| BackendAPI[Backend API]
    BackendAPI -->|3_Salva| PostgreSQL
    
    User -->|4_Clica_Gerar_Video| Frontend
    Frontend -->|5_Envia_tema_bg| BackendAPI
    BackendAPI -->|6_Cria_Job| CeleryQueue[Celery + Redis]
    
    CeleryQueue -->|7_Processa| Pipeline[LangGraph Pipeline]
    Pipeline -->|8a_Gera_Roteiro| Gemini[Gemini 2.5 Flash]
    Pipeline -->|8b_Gera_Imagens_se_necessario| Gemini
    Pipeline -->|8c_Gera_Video| Veo[Veo 3.1]
    
    Pipeline -->|9_Notifica_Progresso| WebSocket
    WebSocket -->|10_Atualiza_UI| Frontend
    
    Pipeline -->|11_Salva_Artifacts| MinIO
    Pipeline -->|12_Atualiza_Status| PostgreSQL
```

## 1. Ajustes no Backend

### 1.1 Remover CRUD de Voices (não necessário no MVP)

**Arquivos a remover:**

- `apps/api/src/avatar_api/api/routers/voices.py`
- `apps/api/src/avatar_api/application/services/voice_service.py`
- `apps/api/src/avatar_api/infrastructure/database/repositories/voice_repository.py`

**Arquivos a atualizar:**

- [`apps/api/src/avatar_api/api/main.py`](apps/api/src/avatar_api/api/main.py) - Remover router de voices
- [`apps/api/src/avatar_api/infrastructure/database/models.py`](apps/api/src/avatar_api/infrastructure/database/models.py) - Remover VoiceModel e FK em AgentModel

### 1.2 Ajustar modelo de Agent

**Atualizar [`apps/api/src/avatar_api/infrastructure/database/models.py`](apps/api/src/avatar_api/infrastructure/database/models.py):**

```python
class AgentModel(Base):
    __tablename__ = "agents"
    
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    personality_description: Mapped[str] = mapped_column(Text, nullable=False)  # sotaque, tiques, personalidade
    reference_images_folder: Mapped[str | None] = mapped_column(String(500), nullable=True)  # ex: "assets/avatar_tiao/photos"
    has_generated_images: Mapped[bool] = mapped_column(default=False)  # True se imagens foram geradas por Gemini
    created_at: Mapped[datetime]
    updated_at: Mapped[datetime]
```

### 1.3 Endpoint de Upload de Imagens

**Criar [`apps/api/src/avatar_api/api/routers/uploads.py`](apps/api/src/avatar_api/api/routers/uploads.py):**

```python
@router.post("/agents/{agent_id}/images")
async def upload_agent_images(
    agent_id: str,
    files: list[UploadFile],
    storage: StorageProvider = Depends(get_storage_provider)
):
    # Upload para MinIO: bucket "avatar-assets", path "agents/{agent_id}/photos/"
    # Atualizar AgentModel.reference_images_folder
```

### 1.4 WebSocket para Progresso

**Criar [`apps/api/src/avatar_api/api/routers/websocket.py`](apps/api/src/avatar_api/api/routers/websocket.py):**

```python
@router.websocket("/ws/jobs/{job_id}")
async def job_progress_websocket(websocket: WebSocket, job_id: str):
    # Conectar ao Redis pub/sub
    # Escutar eventos de progresso: "script_generation", "image_generation", "video_generation", "completed"
    # Enviar JSON para frontend: {"step": "script_generation", "progress": 0.33, "message": "Gerando roteiro..."}
```

### 1.5 LangGraph Pipeline

**Criar [`apps/api/src/avatar_api/application/pipeline/video_generation_graph.py`](apps/api/src/avatar_api/application/pipeline/video_generation_graph.py):**

```python
from langgraph.graph import StateGraph

class VideoGenerationState(TypedDict):
    job_id: str
    agent: Agent
    theme: str
    background: str
    script: str | None
    reference_images: list[str]
    video_url: str | None
    current_step: str
    error: str | None

def create_video_generation_graph():
    workflow = StateGraph(VideoGenerationState)
    
    workflow.add_node("generate_script", generate_script_node)
    workflow.add_node("check_images", check_reference_images_node)
    workflow.add_node("generate_images", generate_images_node)
    workflow.add_node("generate_video", generate_video_node)
    workflow.add_node("save_artifacts", save_artifacts_node)
    
    workflow.set_entry_point("generate_script")
    workflow.add_edge("generate_script", "check_images")
    workflow.add_conditional_edges(
        "check_images",
        lambda state: "generate_images" if not state["reference_images"] else "generate_video"
    )
    workflow.add_edge("generate_images", "generate_video")
    workflow.add_edge("generate_video", "save_artifacts")
    workflow.set_finish_point("save_artifacts")
    
    return workflow.compile()
```

**Nodes:**

- `generate_script_node`: Usa Gemini para criar roteiro baseado em `agent.personality_description + theme`
- `check_reference_images_node`: Verifica se existem imagens em `agent.reference_images_folder` ou no MinIO
- `generate_images_node`: Se não houver imagens, gera 3 imagens com Gemini baseado em `personality_description`
- `generate_video_node`: Chama Veo 3.1 com `script + background + reference_images`
- `save_artifacts_node`: Salva vídeo no MinIO e atualiza Job no banco

**A cada transição de node, publicar evento no Redis para WebSocket.**

### 1.6 Celery Task

**Atualizar [`apps/api/src/avatar_api/infrastructure/tasks/video_tasks.py`](apps/api/src/avatar_api/infrastructure/tasks/video_tasks.py):**

```python
@celery_app.task(bind=True, max_retries=3)
def process_video_generation(self, job_id: str):
    # 1. Buscar Job e Agent do banco
    # 2. Executar LangGraph pipeline
    # 3. Publicar eventos de progresso no Redis
    # 4. Atualizar Job com resultado
```

### 1.7 Providers de IA

**Implementar [`apps/api/src/avatar_api/infrastructure/providers/gemini_script_provider.py`](apps/api/src/avatar_api/infrastructure/providers/gemini_script_provider.py):**

```python
class GeminiScriptProvider(ScriptGenerationProvider):
    async def generate_script(self, personality: str, theme: str, background: str) -> str:
        prompt = f"""
        Você é um roteirista de vídeos curtos para redes sociais.
        
        Personagem: {personality}
        Tema do vídeo: {theme}
        Cenário: {background}
        
        Crie um roteiro de 15-30 segundos para um vídeo do TikTok/Reels.
        O roteiro deve ser energético, cativante e incluir os tiques e sotaque do personagem.
        Retorne apenas o texto que será falado.
        """
        # Chamar Gemini API
        return script_text
```

**Implementar [`apps/api/src/avatar_api/infrastructure/providers/gemini_image_provider.py`](apps/api/src/avatar_api/infrastructure/providers/gemini_image_provider.py):**

```python
class GeminiImageProvider(ImageGenerationProvider):
    async def generate_images(self, personality: str, count: int = 3) -> list[bytes]:
        prompt = f"Gerar {count} imagens de uma pessoa com as seguintes características: {personality}"
        # Chamar Gemini Image API
        return [image1_bytes, image2_bytes, image3_bytes]
```

**Implementar [`apps/api/src/avatar_api/infrastructure/providers/veo_video_provider.py`](apps/api/src/avatar_api/infrastructure/providers/veo_video_provider.py):**

```python
class VeoVideoProvider(VideoGenerationProvider):
    async def generate_video(
        self, 
        script: str, 
        background_prompt: str, 
        reference_images: list[str]
    ) -> str:
        # 1. Chamar Veo 3.1 API com:
        #    - Texto do roteiro (para o áudio/narração)
        #    - Background prompt
        #    - Reference images (URLs do MinIO)
        # 2. Polling até vídeo estar pronto (pode demorar 2-5 min)
        # 3. Retornar URL do vídeo gerado
        return video_url
```

**Criar stub para AudioProvider (preparado para futuro):**

```python
# apps/api/src/avatar_api/application/interfaces/audio_provider.py
class AudioProvider(ABC):
    @abstractmethod
    async def generate_audio(self, text: str, voice_config: dict) -> bytes:
        pass

# Stub atual (não usado no MVP, mas preparado)
class VeoAudioProvider(AudioProvider):
    async def generate_audio(self, text: str, voice_config: dict) -> bytes:
        # No MVP, o áudio vem junto com o vídeo do Veo
        # Esta implementação é apenas um placeholder para manter a arquitetura
        raise NotImplementedError("Veo audio is embedded in video")
```

## 2. Frontend (Next.js)

### 2.1 Estrutura de Páginas

```
apps/web/src/app/
├── page.tsx                    # Home - lista de avatares
├── avatars/
│   ├── new/
│   │   └── page.tsx           # Criar avatar
│   └── [id]/
│       ├── page.tsx           # Detalhes do avatar + gerar vídeo
│       └── edit/
│           └── page.tsx       # Editar avatar
└── layout.tsx                 # Layout principal
```

### 2.2 Componentes

**Criar [`apps/web/src/components/AvatarList.tsx`](apps/web/src/components/AvatarList.tsx):**

```tsx
// Lista de cards de avatares
// Cada card mostra: foto, nome, descrição resumida
// Botões: Ver Detalhes, Editar, Deletar
```

**Criar [`apps/web/src/components/AvatarForm.tsx`](apps/web/src/components/AvatarForm.tsx):**

```tsx
// Formulário com:
// - Input de nome
// - Textarea de personalidade/sotaque/tiques
// - Upload múltiplo de imagens (com preview)
// - Checkbox "Gerar imagens automaticamente" (se não houver upload)
```

**Criar [`apps/web/src/components/VideoGenerationDialog.tsx`](apps/web/src/components/VideoGenerationDialog.tsx):**

```tsx
// Dialog/Modal com:
// - Textarea para tema do vídeo
// - Input para background/cenário
// - Botão "Gerar Vídeo"
```

**Criar [`apps/web/src/components/VideoProgressTracker.tsx`](apps/web/src/components/VideoProgressTracker.tsx):**

```tsx
// Componente que conecta via WebSocket
// Mostra progresso em tempo real:
// ✓ Gerando roteiro... (33%)
// ⏳ Gerando imagens... (66%)
// ⏳ Gerando vídeo... (99%)
// ✓ Concluído! (100%)

// Usa shadcn/ui Progress component
```

**Criar [`apps/web/src/components/VideoList.tsx`](apps/web/src/components/VideoList.tsx):**

```tsx
// Lista de vídeos gerados para um avatar
// Cada item mostra:
// - Thumbnail do vídeo
// - Tema
// - Data de criação
// - Status (processing, completed, failed)
// - Player de vídeo (quando completed)
```

### 2.3 API Client

**Atualizar [`apps/web/src/lib/api-client.ts`](apps/web/src/lib/api-client.ts):**

```typescript
export const apiClient = {
  // Avatares
  async listAvatars() { ... },
  async getAvatar(id: string) { ... },
  async createAvatar(data: CreateAvatarRequest) { ... },
  async updateAvatar(id: string, data: UpdateAvatarRequest) { ... },
  async deleteAvatar(id: string) { ... },
  async uploadAvatarImages(id: string, files: File[]) { ... },
  
  // Jobs (vídeos)
  async createVideoJob(agentId: string, theme: string, background: string) { ... },
  async listVideoJobs(agentId: string) { ... },
  async getVideoJob(id: string) { ... },
};

// WebSocket helper
export function connectJobProgressWebSocket(
  jobId: string,
  onProgress: (data: ProgressEvent) => void
): WebSocket { ... }
```

### 2.4 Fluxo Completo no Frontend

1. **Home (`/`)**: Lista todos avatares cadastrados
2. **Criar Avatar (`/avatars/new`)**: Formulário → Upload imagens → Criar
3. **Detalhes do Avatar (`/avatars/[id]`)**: 

   - Mostra dados do avatar
   - Botão "Gerar Vídeo" → Abre dialog
   - Lista de vídeos gerados (abaixo)

4. **Dialog de Geração**: Input tema + background → Submit
5. **Progress Tracker**: Conecta WebSocket → Mostra progresso em tempo real
6. **Vídeo Concluído**: Aparece na lista → Player para assistir

## 3. Seed de Dados

**Criar [`apps/api/scripts/seed_tiao.py`](apps/api/scripts/seed_tiao.py):**

```python
# Cria avatar Tião com:
# - Nome: "Tião"
# - Personalidade: "Vendedor maluco de produtos inúteis. Sotaque caipira forte, sempre falando 'uai', 'sô' e 'trem bão'. Energético e persuasivo."
# - Pasta de imagens: "assets/avatar_tiao/photos"
# - Verifica se imagens existem, senão marca para gerar
```

## 4. Testes do MVP

### Checklist:

1. [ ] Criar avatar Tião via frontend
2. [ ] Verificar que imagens da pasta `assets/avatar_tiao/photos` são reconhecidas
3. [ ] Criar avatar novo sem imagens (deve gerar com Gemini)
4. [ ] Gerar vídeo com tema "contando como é o desafio de criar filhos" e background "fazenda com vacas"
5. [ ] Acompanhar progresso em tempo real via WebSocket
6. [ ] Verificar vídeo gerado no MinIO
7. [ ] Assistir vídeo na interface (com áudio do Veo)
8. [ ] Listar histórico de vídeos do avatar

## Tecnologias e Integrações

- **Backend**: FastAPI, SQLAlchemy, Alembic, Celery, Redis, LangGraph
- **Frontend**: Next.js 15, React, TypeScript, shadcn/ui, TailwindCSS
- **Storage**: MinIO (S3-compatible)
- **IA Providers**: 
  - Gemini 2.5 Flash (roteiro + imagens)
  - Veo 3.1 (vídeo com áudio embutido)
- **Real-time**: WebSocket + Redis pub/sub

## Estimativa de Implementação

- Backend ajustes: 4-5 horas
- Pipeline LangGraph + Providers: 6-8 horas
- Frontend completo: 8-10 horas
- Integração e testes: 3-4 horas

**Total: ~20-25 horas de desenvolvimento**