using UdonSharp;
using UnityEngine;

/// <summary>押すたびに対象の表示を切り替えるボタン(自分にだけ反映)。鏡・雨音で使用。</summary>
[UdonBehaviourSyncMode(BehaviourSyncMode.None)]
public class ChillToggle : UdonSharpBehaviour
{
    public GameObject[] targets;

    public override void Interact()
    {
        foreach (GameObject t in targets)
        {
            if (t != null) t.SetActive(!t.activeSelf);
        }
    }
}
