import os
from typing import Any, Dict, List, Optional
import httpx
from fastmcp import FastMCP
from pydantic import BaseModel, Field

# MCPサーバーの初期化
fastmcp = FastMCP("Pleasanter MCP Server")

# 環境変数から設定を取得
PLEASANTER_BASE_URL = "http://localhost:50005/"
PLEASANTER_API_KEY = "5126bf113a9d7814bfd355acff2e57405cdbcf83373497d75c9e43e4731491f876d49e992fe7c2186ed1546fce4ebe63168d4ec0a469e157a050cc0499756318"


# ------------------------------------------------------------------------------
# Pydantic モデル定義（PlantUMLのクラス図・API仕様を表現）
# ------------------------------------------------------------------------------


class ScriptApiModel(BaseModel):
    """PleasanterのScript設定を表すモデル"""

    Id: Optional[int] = Field(default=None, description="スクリプトID")
    Title: Optional[str] = Field(default=None, description="スクリプトのタイトル")
    Body: Optional[str] = Field(default=None, description="スクリプトの内容(JavaScript)")
    All: Optional[bool] = Field(default=None, description="すべての画面に適用するか")
    New: Optional[bool] = Field(default=None, description="新規画面に適用するか")
    Edit: Optional[bool] = Field(default=None, description="編集画面に適用するか")
    Index: Optional[bool] = Field(default=None, description="一覧画面に適用するか")
    InEditorColumn: Optional[bool] = Field(default=None, description="エディタ列内で使用するか")
    Disabled: Optional[bool] = Field(default=None, description="無効化するか")


class HtmlApiSettingModel(BaseModel):
    """PleasanterのHtml設定を表すモデル"""

    Id: Optional[int] = Field(default=None, description="HtmlID")
    Title: Optional[str] = Field(default=None, description="Htmlのタイトル")
    Disabled: Optional[bool] = Field(default=None, description="無効化するか")
    Body: Optional[str] = Field(default=None, description="Htmlの内容")
    HtmlPositionType: Optional[str] = Field(
        default=None, description="表示位置タイプ (例: 'Top', 'Bottom')"
    )
    HtmlAll: Optional[bool] = Field(default=None, description="すべての画面に適用するか")
    HtmlNew: Optional[bool] = Field(default=None, description="新規画面に適用するか")
    HtmlEdit: Optional[bool] = Field(default=None, description="編集画面に適用するか")
    HtmlIndex: Optional[bool] = Field(default=None, description="一覧画面に適用するか")
    HtmlCalendar: Optional[bool] = Field(default=None, description="カレンダー画面に適用するか")
    HtmlCrosstab: Optional[bool] = Field(default=None, description="クロス集計画面に適用するか")
    HtmlGantt: Optional[bool] = Field(default=None, description="ガントチャート画面に適用するか")
    HtmlBurnDown: Optional[bool] = Field(default=None, description="バーンダウン画面に適用するか")
    HtmlTimeSeries: Optional[bool] = Field(default=None, description="時系列画面に適用するか")
    HtmlAnaly: Optional[bool] = Field(default=None, description="分析画面に適用するか")
    HtmlKamban: Optional[bool] = Field(default=None, description="かんばん画面に適用するか")
    HtmlImageLib: Optional[bool] = Field(default=None, description="イメージライブラリ画面に適用するか")
    DraftOutputMode: Optional[int] = Field(default=None, description="下書き出力モード")
    DraftKey: Optional[str] = Field(default=None, description="下書きキー")
    Delete: Optional[int] = Field(default=None, description="削除フラグ")

class SiteSettingsApiModel(BaseModel):
    """PleasanterのSiteSettings構造体を表すモデル"""

    Version: Optional[float] = Field(
        default=1.017, description="SiteSettingsのバージョン"
    )
    ReferenceType: Optional[str] = Field(
        default=None,
        description="参照タイプ (例: 'Issues', 'Results', 'Wikis', 'Dashboards')",
    )
    GridColumns: Optional[List[str]] = Field(
        default=None, description="一覧画面（グリッド）に表示する項目名のリスト"
    )
    EditorColumnHash: Optional[Dict[str, List[str]]] = Field(
        default=None, description="エディタ画面のタブ別項目配置リスト (例: {'General': ['IssueId', 'Title']})"
    )
    Scripts: Optional[List[ScriptApiModel]] = Field(
        default=None, description="サイトに設定するスクリプトのリスト"
    )
    Htmls: Optional[List[HtmlApiSettingModel]] = Field(
        default=None, description="サイトに設定するHTMLのリスト"
    )


class UpdateSitePayload(BaseModel):
    """UpdateSite API のリクエストデータ構造"""

    ApiVersion: str = Field(default="1.1", description="APIバージョン（通常は 1.1）")
    ApiKey: Optional[str] = Field(
        default=None, description="APIキー（未指定時は環境変数から補完されます）"
    )
    TenantId: Optional[int] = Field(default=None, description="テナントID")
    Title: Optional[str] = Field(default=None, description="サイト名")
    ReferenceType: Optional[str] = Field(
        default=None, description="参照タイプ (例: 'Issues', 'Results', 'Wikis')"
    )
    ParentId: Optional[int] = Field(default=None, description="親サイトのSiteId")
    InheritPermission: Optional[int] = Field(
        default=None, description="権限継承元のSiteId"
    )
    SiteSettings: Optional[SiteSettingsApiModel] = Field(
        default=None, description="詳細なサイト設定項目"
    )
    VerUp: Optional[bool] = Field(
        default=True, description="バージョンアップを行うかどうか"
    )


# ------------------------------------------------------------------------------
# MCP Tool 定義
# ------------------------------------------------------------------------------


@fastmcp.tool()
async def update_site(
    site_id: int, payload: UpdateSitePayload, api_key: Optional[str] = None
) -> str:
    """Pleasanterのサイト設定（UpdateSite API）を更新します。

    Args:
        site_id: 更新対象のサイトID (SiteId)
        payload: UpdateSitePayloadオブジェクト（Title, ReferenceType, SiteSettings等を含む）
        api_key: 個別に指定する場合のAPIキー (未指定時は環境変数 PLEASANTER_API_KEY を使用)

    Returns:
        Pleasanter APIからのレスポンス JSON 文字列
    """
    key = api_key or PLEASANTER_API_KEY or payload.ApiKey
    if not key:
        return "Error: ApiKey is required. Set PLEASANTER_API_KEY env or provide api_key/ApiKey."

    # PythonオブジェクトからAPIリクエスト用辞書に変換（Noneのフィールドは除外）
    request_data = payload.model_dump(exclude_none=True)
    request_data["ApiKey"] = key

    base_url = PLEASANTER_BASE_URL.rstrip("/")
    url = f"{base_url}/api/items/{site_id}/updatesite"

    async with httpx.AsyncClient(follow_redirects=True) as client:
        try:
            response = await client.post(
                url, json=request_data, headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            return response.text
        except httpx.HTTPStatusError as e:
            return f"HTTP Error {e.response.status_code}: {e.response.text}"
        except Exception as e:
            return f"Error: {str(e)}"


if __name__ == "__main__":
    fastmcp.run()