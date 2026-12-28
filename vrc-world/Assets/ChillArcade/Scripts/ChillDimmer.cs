using UdonSharp;
using UnityEngine;

/// <summary>押すたびに 通常 → 暗め → おやすみ → 通常 と部屋の明るさを変える(自分にだけ反映)。</summary>
[UdonBehaviourSyncMode(BehaviourSyncMode.None)]
public class ChillDimmer : UdonSharpBehaviour
{
    [Tooltip("暗い順に増える段階。0番目=暗め、1番目=おやすみ")]
    public GameObject[] dimLevels;
    private int _level;

    public override void Interact()
    {
        _level = (_level + 1) % (dimLevels.Length + 1);
        for (int i = 0; i < dimLevels.Length; i++)
        {
            if (dimLevels[i] != null) dimLevels[i].SetActive(i == _level - 1);
        }
    }
}
