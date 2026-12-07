// Difficulty: Easy
package arrays;

import java.util.HashMap;
import java.util.Map;

public class LC1_TwoSum {
    static class Solution {
        public int[] twoSum(int[] nums, int target) {
            Map<Integer,Integer> seen = new HashMap<>();
            int[] result = {0,0};
            seen.put(nums[0],0);
            for(int i=1; i<nums.length; i++){
                int curr = nums[i];
                if(seen.containsKey(target-curr)){
                    if(i>seen.get(target-curr)) {
                        result[0] = seen.get(target-curr);
                        result[1] = i;
                    }
                    else {
                        result[0] = i;
                        result[1] = seen.get(target-curr);
                    }
                    return result;
                }
                seen.put(curr,i);
            }
            return result;
        }
    }

    static void main() {
        Solution obj = new Solution();
        int[] nums = {3,2,4};
        int[] ans = obj.twoSum(nums,6);
        for(int i=0; i<ans.length; i++){
            System.out.println(ans[i]);
        }
    }
}
